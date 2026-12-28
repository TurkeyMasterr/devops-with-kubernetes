# TODO-BACKEND: keeps the todo list in Postgres (GET /todos, POST /todos)
# Save as: the_project/todo_backend/backend.py (replaces the 2.6 version)

import json
import os
import signal
import sys
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

import psycopg
from psycopg.rows import dict_row

# Every setting comes from the environment. There are no defaults here on purpose:
# if one is missing, stop at once and name it, so the problem shows in kubectl logs
# (psycopg reads the four PG variables by itself, so they never appear in the code below)
REQUIRED = ["PORT", "PGHOST", "PGUSER", "PGPASSWORD", "PGDATABASE"]
missing = [name for name in REQUIRED if not os.environ.get(name)]
if missing:
    sys.exit(f"Missing environment variables: {', '.join(missing)}")

PORT = int(os.environ["PORT"])
MAX_LENGTH = 140  # a rule of the app, not a setting


def query(sql, params=()):
    """Opens a connection, runs one statement, saves the change and closes again."""
    with psycopg.connect(connect_timeout=3, row_factory=dict_row) as connection:
        cursor = connection.execute(sql, params)
        return cursor.fetchall() if cursor.description else []


def prepare_database():
    """Creates the table if it is not there yet. Tries every 3 seconds until the database answers."""
    while True:
        try:
            query("CREATE TABLE IF NOT EXISTS todos (id SERIAL PRIMARY KEY, text TEXT NOT NULL)")
            print(f"Connected to the database at {os.environ['PGHOST']}", flush=True)
            return
        except psycopg.Error as error:
            print(f"Database at {os.environ['PGHOST']} not ready: {error}", flush=True)
            time.sleep(3)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/todos":
            self.reply_from_database(200, lambda: query("SELECT id, text FROM todos ORDER BY id"))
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

        # %s keeps the text apart from the SQL, so a todo can never run as a command
        self.reply_from_database(
            201, lambda: query("INSERT INTO todos (text) VALUES (%s) RETURNING id, text", (text,))[0]
        )

    def reply_from_database(self, status, run):
        try:
            data = run()
        except psycopg.Error as error:
            print(f"Database error: {error}", flush=True)
            self.reply(500, {"error": "database error, see the logs"})
            return
        self.reply(status, data)

    def reply(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


# Python as PID 1 ignores SIGTERM, so without this every pod delete hangs ~30 s
signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))

prepare_database()
server = HTTPServer(("0.0.0.0", PORT), Handler)
print(f"Server started in port {PORT}", flush=True)
server.serve_forever()

