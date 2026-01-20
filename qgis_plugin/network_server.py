import http.server
import threading
import json
import queue


# Global queues to communicate between Server Thread and Main QGIS Thread
# Request: (command_type, data, response_event, result_container)
request_queue = queue.Queue()

import urllib.parse

class RequestHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        query = urllib.parse.parse_qs(parsed_path.query)

        if path == '/layers':
            self._handle_request('get_layers', None)
        elif path == '/project_info':
            self._handle_request('get_project_info', None)
        elif path == '/fields':
            layer_name = query.get('layer_name', [None])[0]
            self._handle_request('get_fields', {'layer_name': layer_name})
        elif path == '/features':
            layer_name = query.get('layer_name', [None])[0]
            limit = int(query.get('limit', [5])[0])
            self._handle_request('get_features', {'layer_name': layer_name, 'limit': limit})
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path == '/run_script':
            length = int(self.headers.get('content-length', 0))
            script_content = self.rfile.read(length).decode('utf-8')
            self._handle_request('run_script', {'code': script_content})
        else:
            self.send_error(404)

    def _handle_request(self, command, data):
        # Create a synchronization event
        done_event = threading.Event()
        result_container = {}
        
        # Put request in queue for the Main Thread to pick up
        request_queue.put((command, data, done_event, result_container))
        
        # Wait for Main Thread to process
        # Timeout after 30 seconds to prevent hanging
        if done_event.wait(timeout=30):
            response_code = 200
            response_data = result_container.get('result', {'error': 'No result returned'})
            if 'error' in result_container:
                response_code = 500
                response_data = {'error': str(result_container['error'])}
        else:
            response_code = 504
            response_data = {'error': 'Timeout waiting for QGIS main thread'}

        # Send response
        self.send_response(response_code)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(response_data).encode('utf-8'))

    def log_message(self, format, *args):
        # Silence logs to stderr
        return

class NetworkServer(threading.Thread):
    def __init__(self, port=12345):
        super().__init__()
        self.port = port
        self.httpd = None
        self.running = True
        self.daemon = True # Kill thread if main process dies

    def run(self):
        try:
            self.httpd = http.server.HTTPServer(('localhost', self.port), RequestHandler)
            print(f"MCP Bridge running on port {self.port}")
            while self.running:
                self.httpd.handle_request()
        except Exception as e:
            print(f"Server error: {e}")

    def stop(self):
        self.running = False
        # Make one fake request to unblock handle_request if needed, or close socket
        if self.httpd:
            self.httpd.server_close()
