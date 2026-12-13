"""Local HTTP demonstration only; not an API Gateway emulator."""
import sys
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.handler import handler

class Server(BaseHTTPRequestHandler):
    def do_GET(self):
        parts = urlsplit(self.path).path.strip('/').split('/')
        result = handler({'httpMethod':'GET','pathParameters':{'section':parts[1] if len(parts)==2 and parts[0]=='resume' else None}}, None)
        self.send_response(result['statusCode'])
        for k,v in result['headers'].items(): self.send_header(k,v)
        self.end_headers()
        self.wfile.write(result['body'].encode())

if __name__ == '__main__':
    print('Local demo: http://127.0.0.1:8000/resume/personal', flush=True)
    HTTPServer(('127.0.0.1',8000), Server).serve_forever()
