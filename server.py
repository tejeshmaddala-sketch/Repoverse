import json
import os
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError

from analyze import analyze
from fetch import repository, download
from model import rank, explain

ROOT = Path(__file__).parent
HOST = '127.0.0.1:8787'
gate = threading.BoundedSemaphore(2)


def project(url):
    slug = repository(url)
    files, skipped = download(slug)
    return dict(slug=slug, nodes=analyze(files), skipped=skipped)


class Handler(BaseHTTPRequestHandler):
    def send(self, data, status=200, mime='application/json'):
        body = json.dumps(data).encode() if mime == 'application/json' else data
        self.send_response(status)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('X-Frame-Options', 'DENY')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == '/':
            return self.send((ROOT/'index.html').read_bytes(), mime='text/html; charset=utf-8')
        self.send_error(404)

    def do_POST(self):
        if (self.headers.get('Host') != HOST or self.headers.get('Origin') != 'http://' + HOST
                or self.headers.get('Content-Type') != 'application/json'):
            return self.send_error(403)
        try:
            size = int(self.headers['Content-Length'])
            if not 0 < size <= 200000:
                raise ValueError('Invalid request size')
            data = json.loads(self.rfile.read(size))
            with gate:
                if self.path == '/scan':
                    result = project(data['url'])
                elif self.path == '/demo':
                    files = {p.name:p.read_text(encoding='utf8') for p in ROOT.glob('*.py')}
                    result = dict(slug='Repoverse / local demo', nodes=analyze(files), skipped=0)
                elif self.path == '/explain':
                    result = dict(answer=explain(data['code']))
                elif self.path == '/rank':
                    result = dict(scores=rank(data['query'], data['snippets']))
                else:
                    return self.send_error(404)
                self.send(dict(result, ai=bool(os.getenv('REPOVERSE_MODEL'))))
        except ValueError as exc:
            self.send(dict(error=str(exc)), 400)
        except HTTPError as exc:
            self.send(dict(error=f'Upstream error {exc.code}. Check repository or model name.'), 400)
        except Exception:
            self.send(dict(error='Request failed. Check network or local model availability.'), 502)


if __name__ == '__main__':
    server = ThreadingHTTPServer(('127.0.0.1', 8787), Handler)
    print('Repoverse at http://' + HOST)
    if '--open' in sys.argv:
        webbrowser.open('http://' + HOST)
    server.serve_forever()

