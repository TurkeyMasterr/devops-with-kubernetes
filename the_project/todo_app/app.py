import os
import signal
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = int(os.environ.get("PORT", 3000))

PAGE = b"""<!DOCTYPE html>
<html>
  <head><meta charset="utf-8"><title>Todo app</title></head>
  <body>
    <h1>Todo app</h1>
    <p>Served from Kubernetes.</p>
  </body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/":
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(PAGE)))
        self.end_headers()
        self.wfile.write(PAGE)


# Python as PID 1 ignores SIGTERM, so without this every pod delete hangs ~30 s
signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))

server = HTTPServer(("0.0.0.0", PORT), Handler)
# flush=True: stdout is buffered when it isn't a terminal, so kubectl logs would show nothing
print(f"Server started in port {PORT}", flush=True)
server.serve_forever()
