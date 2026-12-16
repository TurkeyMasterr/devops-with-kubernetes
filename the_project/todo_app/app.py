import os
import signal
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = int(os.environ.get("PORT", 3000))


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"todo app\n")


# Python as PID 1 ignores SIGTERM, so without this every pod delete hangs ~30 s
signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))

server = HTTPServer(("0.0.0.0", PORT), Handler)
# flush=True: stdout is buffered when it isn't a terminal, so kubectl logs would show nothing
print(f"Server started in port {PORT}", flush=True)
server.serve_forever()

