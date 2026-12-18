import threading
import xbmc
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs

from resources.lib import prima


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body=b'', ctype='text/plain'):
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-cache')
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(body)

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        parts = urlsplit(self.path)
        if parts.path == '/health':
            return self._send(200, b'ok')
        if parts.path != '/prima.m3u8':
            return self._send(404)
        source = (parse_qs(parts.query).get('u') or [''])[0]
        if not prima.is_allowed_source(source):
            return self._send(403)
        try:
            body = prima.build_playlist(source).encode('utf-8')
        except Exception as exc:
            xbmc.log('[Telkuj.sk][Prima] Playlist failed: ' + type(exc).__name__, xbmc.LOGERROR)
            return self._send(502)
        self._send(200, body, 'application/vnd.apple.mpegurl')

    def log_message(self, *args):
        pass


def start():
    try:
        server = ThreadingHTTPServer(('127.0.0.1', prima.LOCAL_PORT), Handler)
    except OSError as exc:
        xbmc.log('[Telkuj.sk][Prima] Lokalny server sa nespustil: %s' % type(exc).__name__, xbmc.LOGERROR)
        return None
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server
