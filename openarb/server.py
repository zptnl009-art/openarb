"""Loopback-only research dashboard. Never expose this development server."""
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
from .replay import replay


def make_handler(quotes,settings,source):
    frames = [{'timestamp':t,'opportunities':[asdict(o) for o in rows]} for t,rows in replay(quotes,settings)]
    payload = json.dumps({'mode':'simulation','source':source,'settings':asdict(settings),'frames':frames},default=str).encode()
    html = Path(__file__).with_name('dashboard.html').read_bytes()
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            # Block cross-origin and DNS-rebinding requests to loopback server.
            host = self.headers.get('Host','')
            if host not in (f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}'):
                self.send_error(403); return
            if self.path == '/':
                body,kind = html,'text/html; charset=utf-8'
            elif self.path == '/api/replay':
                body,kind = payload,'application/json'
            else:
                self.send_error(404); return
            self.send_response(200)
            self.send_header('Content-Type',kind)
            self.send_header('Content-Length',str(len(body)))
            self.send_header('Cache-Control','no-store')
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers()
            self.wfile.write(body)
    return Handler


def serve(quotes,settings,port=8765,source='CSV'):
    with ThreadingHTTPServer(('127.0.0.1',port),make_handler(quotes,settings,source)) as server:
        print(f'OpenArb simulation: http://127.0.0.1:{server.server_port}',flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
