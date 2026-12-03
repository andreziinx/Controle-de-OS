# -*- coding: utf-8 -*-
# Servidor local de teste: entrega os arquivos SEM cache.
import http.server
import functools


class SemCache(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()


if __name__ == "__main__":
    handler = functools.partial(SemCache, directory=".")
    http.server.ThreadingHTTPServer(("127.0.0.1", 5177), handler).serve_forever()
