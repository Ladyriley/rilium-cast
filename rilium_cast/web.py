"""Loopback-only stdlib server; no external assets, persistence or network calls."""
import json
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
from .core import ROOT, ValidationError, validate_cast, analyze_script, prompt, reference_prompts, casting_book, compare_identity, validate_project
from .adapters import get_adapter, ImageRequest

MAX_BODY = 2_000_000

class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def send(self, status, data, content_type='application/json; charset=utf-8'):
        if not isinstance(data, bytes):
            data = (json.dumps(data,ensure_ascii=False) if not isinstance(data,str) else data).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' blob:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        self.end_headers(); self.wfile.write(data)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == '/':
            self.send(200, (ROOT/'ui.html').read_text(encoding='utf-8').replace('__TOKEN__', self.server.token), 'text/html; charset=utf-8')
        elif path == '/api/examples':
            self.send(200, {'actors':json.loads((ROOT/'examples/actors.json').read_text(encoding='utf-8')), 'script':(ROOT/'examples/script.txt').read_text(encoding='utf-8')})
        elif path == '/health': self.send(200, {'status':'ok','version':'0.1.1','image_backend':'not_connected'})
        else: self.send(404, {'error':'Not found'})

    def do_POST(self):
        if self.headers.get('X-Rilium-Token') != self.server.token:
            self.send(403, {'error':'Reload the local app to obtain the session token'}); return
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if not 0 < size <= MAX_BODY:
                self.send(413, {'error':'Request must be 1–2000000 bytes'}); return
            body = json.loads(self.rfile.read(size).decode('utf-8'))
            if type(body) is not dict: raise ValidationError('Expected JSON object')
            path = urlsplit(self.path).path
            if path == '/api/analyze': result = analyze_script(body['script'])
            elif path == '/api/project/validate':
                validate_project(body); result = {'valid':True,'format':'rilium-cast-project','version':1}
            elif path == '/api/validate':
                actors = validate_cast(body['actors']); result = {'valid':True,'actor_count':len(actors)}
            elif path == '/api/prompt':
                result = prompt(body['actor'],body['scene'],body.get('shot','medium shot'),body.get('emotion','calm'),body.get('wardrobe_index',0))
            elif path == '/api/references': result = reference_prompts(body['actor'])
            elif path == '/api/compare': result = compare_identity(body['baseline'],body['candidate'])
            elif path == '/api/book':
                result = casting_book(body['actors'],body.get('script',''))
                self.send(200,result,'text/html; charset=utf-8'); return
            elif path == '/api/image':
                result = get_adapter().generate(ImageRequest(body.get('positive',''),body.get('negative','')))
            else: self.send(404,{'error':'Not found'}); return
            self.send(200,result)
        except (ValueError, KeyError, TypeError, UnicodeError) as exc:
            self.send(400, {'error':str(exc)})

def make_server(port=8765):
    server = ThreadingHTTPServer(('127.0.0.1',port),Handler)
    server.token = secrets.token_urlsafe(32)
    return server

def serve(port=8765):
    with make_server(port) as server:
        print('RILIUM Cast v0.1: http://127.0.0.1:'+str(server.server_port),flush=True)
        print('Offline mode. Ctrl+C to stop. Drafts autosave in browser storage; download project backups.',flush=True)
        try: server.serve_forever()
        except KeyboardInterrupt: pass
