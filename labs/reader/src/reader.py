"""Synthetic inventory endpoint for a disposable lab."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import os

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/health':
            body = b'ready\n'
        elif self.path == '/batch':
            name = os.environ.get('REPORT', 'good')
            if name == 'volume':
                path = Path('/reports/batch.txt')
            elif name in ('good', 'duplicate'):
                path = Path(__file__).resolve().parent.parent / 'fixtures' / (name + '.txt')
            else:
                self.send_error(503)
                return
            try:
                with path.open('rb') as stream:
                    body = stream.read(4097)
            except OSError:
                self.send_error(503)
                return
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header('Content-Type', 'text/plain')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == '__main__':
    HTTPServer((os.getenv('BIND', '0.0.0.0'), 8080), Handler).serve_forever()
