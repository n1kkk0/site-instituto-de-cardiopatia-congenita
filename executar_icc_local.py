
"""Prévia local do ICC com a mesma API usada na Vercel."""

import os

from http.server import (
    SimpleHTTPRequestHandler,
    ThreadingHTTPServer
)

from pathlib import Path
from urllib.parse import urlsplit

from api.formularios import handler


# ==========================================
# CONFIGURAÇÕES
# ==========================================

PORT = 4186

ORIGIN = f"http://127.0.0.1:{PORT}"

DIST = Path(__file__).resolve().parent / "dist"


# ==========================================
# SERVIDOR LOCAL
# ==========================================

class LocalServer(SimpleHTTPRequestHandler, handler):

    def __init__(self, *args, **kwargs):

        super().__init__(
            *args,
            directory=str(DIST),
            **kwargs
        )

    def do_POST(self):

        if urlsplit(self.path).path != "/api/formularios":

            return self.reply(
                404,
                {
                    "error": "Rota de envio não encontrada."
                }
            )

        # Ignorar IP fornecido pelo cliente.

        if "x-vercel-forwarded-for" in self.headers:

            del self.headers["x-vercel-forwarded-for"]

        self.headers["x-vercel-forwarded-for"] = (
            self.client_address[0]
        )

        return handler.do_POST(self)

    def list_directory(self, path):

        self.send_error(404)

        return None


# ==========================================
# INICIALIZAÇÃO
# ==========================================

if __name__ == "__main__":

    os.environ["ICC_SITE_ORIGIN"] = ORIGIN

    if not (DIST / "index.html").is_file():

        raise SystemExit(
            "Execute build.ps1 antes de iniciar a prévia."
        )

    required = (
        "BREVO_API_KEY",
        "ICC_EMAIL_FROM",
        "ICC_EMAIL_TO",
        "UPSTASH_REDIS_REST_URL",
        "UPSTASH_REDIS_REST_TOKEN"
    )

    missing = [
        name
        for name in required
        if not os.environ.get(name, "").strip()
    ]

    forms_enabled = (
        os.environ.get("ICC_FORMS_ENABLED", "0")
        .strip() == "1"
    )

    with ThreadingHTTPServer(
        ("127.0.0.1", PORT),
        LocalServer
    ) as server:

        print("=" * 50)
        print("ICC - INSTITUTO DE CARDIOPATIA CONGÊNITA")
        print("=" * 50)

        print(f"Site: {ORIGIN}/")
        print(f"API: {ORIGIN}/api/formularios")
        print("Provedor de email: Brevo")
        print("Proteção de envios: Upstash Redis")

        print("-" * 50)

        if missing:

            print("[AVISO] Variáveis ausentes:")

            for name in missing:

                print(f" - {name}")

        else:

            print("[OK] Variáveis de ambiente configuradas.")

        if forms_enabled:

            print("[OK] Formulários habilitados.")

        else:

            print("[AVISO] Formulários desabilitados.")

        if not missing and forms_enabled:

            print("[OK] Ambiente pronto para testes de envio.")

        else:

            print("[AVISO] Envio de emails indisponível.")

        print("-" * 50)
        print("Utilize apenas dados fictícios nos testes.")
        print("Pressione Ctrl+C para encerrar.")
        print("=" * 50, flush=True)

        try:

            server.serve_forever()

        except KeyboardInterrupt:

            print("\nServidor ICC encerrado.")
