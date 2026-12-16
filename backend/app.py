import json
import socket
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 5000


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps({
            "message": "hello from backend",
            "port": PORT,
            "server": socket.gethostname(),
            "pid": os.getpid(),
            "path": self.path,
            "client_ip_seen": self.client_address[0],
            "x_real_ip": self.headers.get("X-Real-IP"),
            "x_forwarded_for": self.headers.get("X-Forwarded-For"),
            "host": self.headers.get("Host"),
        }, indent=2).encode()

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    print(f"backend listening on 127.0.0.1:{PORT}")
    HTTPServer((os.getenv("HOST", "127.0.0.1"), PORT), Handler).serve_forever()
