"""Synthetic inventory endpoint for a disposable lab."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import os

if __package__:
    from .report import LIMIT, PREVIOUS, decode, identity
else:
    from report import LIMIT, PREVIOUS, decode, identity

class Handler(BaseHTTPRequestHandler):
    report_path = Path('/reports/batch.report')

    def do_GET(self):
        metadata = None
        if self.path == '/health':
            body = b'ready\n'
        elif self.path == '/batch':
            name = os.environ.get('REPORT', 'good')
            try:
                if name == 'volume':
                    with self.report_path.open('rb') as stream:
                        metadata, body = decode(stream)
                elif name in ('good', 'duplicate'):
                    path = Path(__file__).resolve().parent.parent / 'fixtures' / (name + '.txt')
                    with path.open('rb') as stream:
                        body = stream.read(LIMIT + 1)
                    metadata = identity('inventory', os.getenv('IMAGE_REPORT_SLOT', PREVIOUS), 'image-1')
                else:
                    self.send_error(503)
                    return
            except (OSError, ValueError):
                self.send_error(503)
                return
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header('Content-Type', 'text/plain')
        self.send_header('Content-Length', str(len(body)))
        if metadata is not None:
            for key, value in metadata.items():
                self.send_header('X-Report-' + key.replace('_', '-'), str(value))
        self.end_headers()
        self.wfile.write(body)

if __name__ == '__main__':
    HTTPServer((os.getenv('BIND', '0.0.0.0'), 8080), Handler).serve_forever()
