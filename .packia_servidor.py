# -*- coding: utf-8 -*-
# Servidor local de teste:
#  - "_publicar?v=xxx"  -> troca a versão do sw.js (como um push no GitHub)
#  - "_resultado?..."   -> grava o resultado do teste na tela (stdout)
#  - "/abrirteste"      -> entrega a página de teste no escopo da raiz, mas
#                          fora do service worker (/teste_app/...), para o teste
#                          nunca ser recarregado pelo próprio app.
import http.server
import functools
import re
import urllib.parse

ESTADO = {"versao": "manutencao-v39"}
ULTIMO = {"txt": "(sem resultado ainda)"}


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def _texto(self, corpo, tipo="text/plain; charset=utf-8"):
        dados = corpo.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(dados)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(dados)

    def do_GET(self):
        caminho = self.path.split("?")[0]

        if caminho == "/_publicar":
            m = re.search(r"v=([\w.-]+)", self.path)
            if m:
                ESTADO["versao"] = m.group(1)
            print("PUBLICADO: " + ESTADO["versao"], flush=True)
            return self._texto("publicado " + ESTADO["versao"])

        if caminho == "/_resultado":
            q = urllib.parse.urlparse(self.path).query
            ULTIMO["txt"] = urllib.parse.unquote(q)
            print("\n===== RESULTADO DO TESTE =====", flush=True)
            for linha in ULTIMO["txt"].split(" | "):
                print(linha, flush=True)
            print("==============================\n", flush=True)
            return self._texto("ok")

        if caminho == "/_ver":
            return self._texto(ULTIMO["txt"].replace(" | ", "\n"))

        if caminho == "/_fim":
            print("\nFIM DO TESTE", flush=True)
            return self._texto("fim")

        # página de teste servida em /teste_app/ (fora do service worker)
        if caminho.startswith("/teste_app/"):
            try:
                with open(".packia_teste_upd.html", "r", encoding="utf-8") as f:
                    html = f.read()
            except OSError:
                return self._texto("teste nao encontrado")
            # sobe dois níveis: /teste_app/ -> raiz do app
            html = html.replace('"index.html', '"../index.html').replace('"sw.js', '"../sw.js')
            html = html.replace('"/sw.js', '"/sw.js')
            return self._texto(html, "text/html; charset=utf-8")

        if caminho == "/sw.js":
            with open("sw.js", "r", encoding="utf-8") as f:
                txt = f.read()
            txt = re.sub(r'var VERSAO = "[^"]*"', 'var VERSAO = "' + ESTADO["versao"] + '"', txt)
            return self._texto(txt, "application/javascript; charset=utf-8")

        # index.html e pwa.js servidos de verdade: assim a pagina do teste fica no
        # escopo do service worker (precisa estar sob "/"), como no app publicado
        if caminho in ("/index.html", "/"):
            arquivo = "index.html"
        elif caminho == "/pwa.js":
            arquivo = "pwa.js"
        elif caminho == "/teste.html":
            # a pagina de teste em si (fora do cache do app)
            try:
                with open(".packia_teste_upd.html", "r", encoding="utf-8") as f:
                    return self._texto(f.read(), "text/html; charset=utf-8")
            except OSError:
                return self._texto("teste nao encontrado")
        else:
            arquivo = None

        if arquivo:
            try:
                with open(arquivo, "rb") as f:
                    dados = f.read()
            except OSError:
                return self._texto("arquivo nao encontrado: " + arquivo)
            tipo = "text/html; charset=utf-8" if arquivo.endswith(".html") else "application/javascript; charset=utf-8"
            self.send_response(200)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(dados)
            return

        return super().do_GET()

    def log_message(self, fmt, *args):
        return

    def do_HEAD(self):
        # o navegador manda HEAD ao bater no sw.js; responde sem corpo
        self.do_GET()


if __name__ == "__main__":
    handler = functools.partial(Handler, directory=".")
    print("servidor de teste em http://127.0.0.1:5181/teste.html", flush=True)
    http.server.ThreadingHTTPServer(("127.0.0.1", 5181), handler).serve_forever()
