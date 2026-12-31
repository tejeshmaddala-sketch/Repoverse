import json
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError

from analyze import analyze
from fetch import repository, download
from model import build_graph

ROOT = Path(__file__).parent
HOST = '127.0.0.1:8787'
PAGES = {
    '/': ('index.html', 'text/html'),
    '/style.css': ('style.css', 'text/css'),
    '/app.js': ('app.js', 'text/javascript'),
}


def project(url):
    if url:
        name = repository(url)
        files, skipped = download(name)
    else:
        name = 'Repoverse demo'
        files = {}
        for path in sorted(ROOT.glob('*.py')):
            files[path.name] = path.read_text(encoding='utf8')
        skipped = 0

    nodes = analyze(files)
    return {'name': name, 'files': build_graph(nodes), 'skipped': skipped}


class Handler(BaseHTTPRequestHandler):
    def reply(self, body, content_type, status=200):
        self.send_response(status)
        self.send_header('Content-Type', content_type + '; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('X-Frame-Options', 'DENY')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path not in PAGES:
            return self.send_error(404)
        filename, content_type = PAGES[self.path]
        self.reply((ROOT / filename).read_bytes(), content_type)

    def do_POST(self):
        if self.path != '/scan':
            return self.send_error(404)
        if self.headers.get('Host') != HOST or self.headers.get('Origin') != 'http://' + HOST:
            return self.send_error(403)

        try:
            size = int(self.headers.get('Content-Length', '0'))
            if not 0 <= size <= 512:
                raise ValueError('Enter a shorter GitHub URL.')
            url = self.rfile.read(size).decode().strip()
            result = project(url)
        except HTTPError:
            return self.send_error_text('Check that the repository exists and is public.')
        except ValueError as problem:
            return self.send_error_text(str(problem))
        except OSError:
            return self.send_error_text('Could not reach GitHub. Try the offline demo.')
        self.reply(json.dumps(result).encode(), 'application/json')

    def send_error_text(self, message):
        self.reply(message.encode(), 'text/plain', 400)


if __name__ == '__main__':
    server = ThreadingHTTPServer(('127.0.0.1', 8787), Handler)
    print('Open http://' + HOST)
    if '--open' in sys.argv:
        webbrowser.open('http://' + HOST)
    server.serve_forever()

