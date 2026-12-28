"""Receptor mínimo para o Monitor de Rede do Curanda. Só usa a biblioteca padrão do Python.

    set TOKEN=um-segredo-longo-e-aleatorio
    python receptor_exemplo.py

Escuta em 127.0.0.1:8080. Para receber de outro PC, ponha um proxy ou túnel HTTPS na frente."""
import hmac
import json
import os
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer

TOKEN = os.environ["TOKEN"]
PORTA = int(os.environ.get("PORTA", "8080"))
MAXIMO = 256 * 1024
banco = sqlite3.connect(os.environ.get("BANCO", "lotes.db"))
banco.execute("CREATE TABLE IF NOT EXISTS lotes(lote_id TEXT PRIMARY KEY, recebido TEXT DEFAULT CURRENT_TIMESTAMP, corpo TEXT)")


class Receptor(BaseHTTPRequestHandler):
    timeout = 15

    def responder(self, codigo):
        self.send_response(codigo)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_POST(self):
        enviado = self.headers.get("Authorization", "").encode("latin-1", "replace")
        if not hmac.compare_digest(enviado, f"Bearer {TOKEN}".encode()):
            return self.responder(401)
        if self.path != "/api/rede/pc/lote":
            return self.responder(404)
        try:
            tamanho = int(self.headers.get("Content-Length", ""))
            if not 0 < tamanho <= MAXIMO:
                return self.responder(413)
            lote = json.loads(self.rfile.read(tamanho))
            lote_id = lote["lote_id"]
            if not isinstance(lote_id, str):
                raise TypeError
        except (ValueError, KeyError, TypeError):
            return self.responder(400)
        with banco:         # lote repetido não duplica, e também responde 200
            banco.execute("INSERT OR IGNORE INTO lotes(lote_id, corpo) VALUES(?, ?)",
                          (lote_id, json.dumps(lote, ensure_ascii=False)))
        self.responder(200)


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", PORTA), Receptor).serve_forever()
