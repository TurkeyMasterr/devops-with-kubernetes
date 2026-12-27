# TODO-BACKEND: keeps the todo list in memory (GET /todos, POST /todos)
# Save as: the_project/todo_backend/backend.py (replaces the 2.2 version)

import json
import os
import signal
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

# Every setting comes from the environment. There are no defaults here on purpose:
# if one is missing, stop at once and name it, so the problem shows in kubectl logs
REQUIRED = ["PORT"]
missing = [name for name in REQUIRED if not os.environ.get(name)]
if missing:
    sys.exit(f"Missing environment variables: {', '.join(missing)}")

PORT = int(os.environ["PORT"])
MAX_LENGTH = 140  # a rule of the app, not a setting

# Kept in memory only: a restart of this process empties the list
todos = []


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/todos":
            self.reply(200, todos)
        else:
            self.reply(404, {"error": "not found"})

    def do_POST(self):
        # Read the body first, so the connection closes cleanly even on an error
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if self.path != "/todos":
            self.reply(404, {"error": "not found"})
            return

        try:
            text = json.loads(body)["text"].strip()
        except (ValueError, KeyError, TypeError, AttributeError):
            self.reply(400, {"error": 'send JSON like {"text": "Buy milk"}'})
            return
        # The browser checks the length too, but anyone can skip the browser
        if not 1 <= len(text) <= MAX_LENGTH:
            self.reply(400, {"error": f"a todo needs 1 to {MAX_LENGTH} characters"})
            return

        todo = {"id": len(todos) + 1, "text": text}
        todos.append(todo)
        print(f"Created todo {todo['id']}", flush=True)
        self.reply(201, todo)

    def reply(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


# Python as PID 1 ignores SIGTERM, so without this every pod delete hangs ~30 s
signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))

server = HTTPServer(("0.0.0.0", PORT), Handler)
print(f"Server started in port {PORT}", flush=True)
server.serve_forever()

