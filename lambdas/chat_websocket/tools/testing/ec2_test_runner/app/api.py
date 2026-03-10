import asyncio
import json
import logging
from http.server import BaseHTTPRequestHandler, HTTPServer
from executor import execute_test_cases  # Import the function

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AsyncTestHandler(BaseHTTPRequestHandler):
    async def _handle_request(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        try:
            action = post_data.decode('utf-8').strip()
            logger.info(f"Received action: {action}")

            if not action:
                raise ValueError("Request body must contain a non-empty action string.")

            # Execute the action
            result = await execute_test_cases(action)
            logger.info(f"Test result: {result}")

            # Ensure that all values in result are serializable
            sanitized_result = self._sanitize_result(result)

            # Send response
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(sanitized_result).encode('utf-8'))

        except ValueError as e:
            self.send_response(400)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))
        except Exception as e:
            logging.exception("Error during test execution:")
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"error": "Internal server error"}).encode('utf-8'))

    def _sanitize_result(self, result):
        """
        Ensure that all values in the result dictionary are serializable.
        This function will convert non-string values to strings, if necessary.
        """
        # If result is a Pydantic model or custom object, convert it to a dictionary
        if hasattr(result, 'dict'):
            result = result.dict()

        # Now safely process the dictionary
        sanitized_result = {}
        for key, value in result.items():
            # Convert all values to strings, including the agent_history_path
            sanitized_result[key] = str(value) if value is not None else 'None'
        return sanitized_result

    def do_POST(self):
        asyncio.run(self._handle_request())


def run(server_class=HTTPServer, handler_class=AsyncTestHandler, port=8000):
    logging.info(f"Starting HTTP server on port {port}...")
    server_address = ('0.0.0.0', port)
    httpd = server_class(server_address, handler_class)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    httpd.server_close()
    logging.info("Stopping HTTP server.")
