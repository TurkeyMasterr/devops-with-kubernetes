import html
import os
import signal
import sys
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = int(os.environ.get("PORT", 3000))
IMAGE_FILE = os.environ.get("IMAGE_FILE", "/data/image.jpg")
IMAGE_URL = os.environ.get("IMAGE_URL", "https://picsum.photos/1200")
IMAGE_MAX_AGE = int(os.environ.get("IMAGE_MAX_AGE", 600))  # seconds

# Hardcoded for now: a later exercise will load these from somewhere else
TODOS = [
    "Learn how a PersistentVolume works",
    "Finish chapter 2 of the Kubernetes course",
    "Apply to five jobs this week",
]
TODO_ITEMS = "\n".join(f"      <li>{html.escape(todo)}</li>" for todo in TODOS)

PAGE = f"""<!DOCTYPE html>
<html>
  <head><meta charset="utf-8"><title>Todo app</title></head>
  <body>
    <h1>Todo app</h1>
    <img src="/image" alt="Random picture" width="600">
    <div>
      <input type="text" maxlength="140" placeholder="New todo (max 140 characters)" size="50">
      <button type="button">Send</button>
    </div>
    <ul>
{TODO_ITEMS}
    </ul>
    <p>Served from Kubernetes.</p>
  </body>
</html>
""".encode()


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
    def do_GET(self):
        if self.path == "/":
            self.reply("text/html; charset=utf-8", PAGE)
        elif self.path == "/image":
            self.send_image()
        else:
            self.send_error(404)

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

