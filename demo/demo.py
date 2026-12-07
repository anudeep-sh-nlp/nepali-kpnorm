"""Local demo page. usage: python3 demo.py [dictionary.json]   then open http://127.0.0.1:8765"""
import html, os, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', 'engine'))
from kpnorm import Rules, normalize
RULES = Rules(os.path.join(here, '..', 'rules'), sys.argv[1] if len(sys.argv) > 1 else None)

def page(text=''):
    result = ''
    if text:
        out, records = normalize(RULES, text)
        rows = ''.join('<tr>' + ''.join(f'<td>{html.escape(str(e[k]))}</td>' for k in ('action', 'before', 'after', 'rule', 'page')) + '</tr>'
                       for r in records for e in r['events'])
        result = (f'<h2>Result</h2><p class=out>{html.escape(out)}</p><h2>Why</h2>'
                  f'<table><tr><th>action<th>written<th>rule form<th>rule<th>book page</tr>{rows}</table>')
    return ('<!doctype html><meta charset=utf-8><title>kpnorm demo</title><style>body{font-family:sans-serif;max-width:50em;margin:2em auto}'
            'textarea{width:100%;height:9em;font-size:1.1em}.out{font-size:1.2em;white-space:pre-wrap}td,th{border:1px solid #ccc;padding:3px 8px}'
            'table{border-collapse:collapse}</style><h1>Kalebung Prastavana normalizer (unverified draft)</h1>'
            f'<form method=post><textarea name=t>{html.escape(text)}</textarea><p><button>Normalize</button></form>{result}')

class H(BaseHTTPRequestHandler):
    def send(self, body):
        self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.end_headers()
        self.wfile.write(body.encode())
    def do_GET(self): self.send(page())
    def do_POST(self):
        n = min(int(self.headers.get('Content-Length', 0)), 200000)
        self.send(page(parse_qs(self.rfile.read(n).decode()).get('t', [''])[0].replace('\r', '')))
    def log_message(self, *a): pass

if __name__ == '__main__':
    print('open http://127.0.0.1:8765  (Ctrl+C to stop)'); HTTPServer(('127.0.0.1', 8765), H).serve_forever()
