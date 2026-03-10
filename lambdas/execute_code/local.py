import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from http.server import HTTPServer, BaseHTTPRequestHandler
import json
from app import lambda_handler


class RequestHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers["Content-Length"])
        post_data = self.rfile.read(content_length)
        event = json.loads(post_data.decode("utf-8"))

        result = lambda_handler(event, None)

        self.send_response(result["statusCode"])
        self.send_header("Content-type", "application/json")
        self.end_headers()
        self.wfile.write(result["body"].encode("utf-8"))


def run_local_server(port=9000):
    server_address = ("", port)
    httpd = HTTPServer(server_address, RequestHandler)
    print(f"Starting server on port {port}...")
    httpd.serve_forever()


if __name__ == "__main__":
    run_local_server()
