# TODO-APP: serves the web page and the picture, and gets the todos from todo-backend
# Save as: the_project/todo_app/app.py (replaces the 2.6 version)

import html
import json
import os
import signal
import sys
import time
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

# Every setting comes from the environment. There are no defaults here on purpose:
# if one is missing, stop at once and name it, so the problem shows in kubectl logs
REQUIRED = ["PORT", "TODO_BACKEND_URL", "IMAGE_URL", "IMAGE_FILE", "IMAGE_MAX_AGE"]
missing = [name for name in REQUIRED if not os.environ.get(name)]
if missing:
    sys.exit(f"Missing environment variables: {', '.join(missing)}")

PORT = int(os.environ["PORT"])
TODO_BACKEND_URL = os.environ["TODO_BACKEND_URL"]  # full address of the todo list
IMAGE_URL = os.environ["IMAGE_URL"]  # where new pictures come from
IMAGE_FILE = os.environ["IMAGE_FILE"]  # where the picture is saved, inside the volume
IMAGE_MAX_AGE = int(os.environ["IMAGE_MAX_AGE"])  # seconds

# Always dark, whatever the browser or laptop is set to.
# color-scheme makes the browser's own parts (input, button, scrollbar) dark too
STYLE = """<style>
      :root { color-scheme: dark; }
      body { background: #121212; color: #e8e8e8; font-family: sans-serif; margin: 2rem; }
      img { max-width: 100%; border-radius: 8px; }
      form { margin: 1rem 0; }
    </style>"""

PAGE = """<!DOCTYPE html>
<html>
  <head><meta charset="utf-8"><title>Todo app</title><!-- STYLE --></head>
  <body>
    <h1>Todo app</h1>
    <img src="/image" alt="Random picture" width="600">
    <form method="post" action="/add">
      <input type="text" name="todo" required maxlength="140" placeholder="New todo (max 140 characters)" size="50">
      <button type="submit">Send</button>
    </form>
    <!-- TODOS -->
    <p>Served from Kubernetes and deployed by Github Actions </p>
  </body>
</html>
""".replace("<!-- STYLE -->", STYLE)


def call_backend(new_todo=None):
    """GET the list from todo-backend, or POST new_todo to it if one is given."""
    data = None if new_todo is None else json.dumps({"text": new_todo}).encode()
    # urllib sends a POST when there is data, and a GET when there is none
    request = urllib.request.Request(
        TODO_BACKEND_URL, data=data, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=5) as response:
        return json.load(response)


def render_page():
    """Build the page with the todos the backend has right now."""
    try:
        items = "".join(f"<li>{html.escape(todo['text'])}</li>" for todo in call_backend())
        todos = f"<ul>{items}</ul>"
    except (OSError, ValueError) as err:
        # The picture and the form still work, so show the page and name the problem
        print(f"Could not get todos from {TODO_BACKEND_URL}: {err}", flush=True)
        todos = f"<p>Could not load todos: {html.escape(str(err))}</p>"
    return PAGE.replace("<!-- TODOS -->", todos).encode()


def fetch_image():
    """Download a new picture. Return False and keep the old one if that fails."""
    request = urllib.request.Request(IMAGE_URL, headers={"User-Agent": "todo-app"})
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            data = response.read()
        # Write to a second file, then swap, so a crash never leaves half a picture
        with open(IMAGE_FILE + ".tmp", "wb") as f:
            f.write(data)
        os.replace(IMAGE_FILE + ".tmp", IMAGE_FILE)
    except OSError as err:
        print(f"Could not get a new picture: {err}", flush=True)
        return False
    print(f"Saved a new picture ({len(data)} bytes)", flush=True)
    return True


class Handler(BaseHTTPRequestHandler):
    # Python's built-in error page is white, so give it the same style.
    # It is a % template, which is why the % in the style is doubled
    error_message_format = BaseHTTPRequestHandler.error_message_format.replace(
        "</head>", STYLE.replace("%", "%%") + "</head>"
    )

    def do_GET(self):
        if self.path == "/":
            self.reply("text/html; charset=utf-8", render_page())
        elif self.path == "/image":
            self.send_image()
        else:
            self.send_error(404)

    def do_POST(self):
        # Read the body first, so the connection closes cleanly even on an error
        body = self.rfile.read(int(self.headers.get("Content-Length", 0))).decode()
        if self.path != "/add":
            self.send_error(404)
            return
        # The browser sends the form as todo=Buy+milk
        text = urllib.parse.parse_qs(body).get("todo", [""])[0]
        try:
            call_backend(text)
        except (OSError, ValueError) as err:
            print(f"Could not save a todo to {TODO_BACKEND_URL}: {err}", flush=True)
            self.send_error(502, "Todo not saved", str(err))
            return
        # Send the browser back to GET /, so a page refresh does not add the todo again
        self.send_response(303)
        self.send_header("Location", "/")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def send_image(self):
        if not os.path.exists(IMAGE_FILE) and not fetch_image():
            self.send_error(502, "No picture available")
            return
        with open(IMAGE_FILE, "rb") as f:
            self.reply("image/jpeg", f.read())
        # The file's own timestamp is the clock, so the age survives a restart.
        # An expired picture is sent one last time, then replaced for the next request.
        if time.time() - os.path.getmtime(IMAGE_FILE) > IMAGE_MAX_AGE:
            fetch_image()

    def reply(self, content_type, body):
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")  # the browser must not keep its own copy
        self.end_headers()
        self.wfile.write(body)


# Python as PID 1 ignores SIGTERM, so without this every pod delete hangs ~30 s
signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))

# Stop at once if the volume is missing or read-only, so the problem shows in kubectl logs
folder = os.path.dirname(IMAGE_FILE)
if not os.access(folder, os.W_OK):
    sys.exit(f"Cannot write to {folder} as uid {os.getuid()}")

server = HTTPServer(("0.0.0.0", PORT), Handler)
# flush=True: stdout is buffered when it isn't a terminal, so kubectl logs would show nothing
print(f"Server started in port {PORT}", flush=True)
server.serve_forever()

