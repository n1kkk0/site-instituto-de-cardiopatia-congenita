
import json

from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow


SCOPES = [
    "https://www.googleapis.com/auth/gmail.send"
]

BASE_DIR = Path(__file__).resolve().parent

CREDENCIAIS = BASE_DIR / "credentials.json"

ARQUIVO_SAIDA = BASE_DIR / ".env.oauth.local"


def main():

    if not CREDENCIAIS.exists():

        print(
            "Arquivo credentials.json não encontrado."
        )

        return

    if ARQUIVO_SAIDA.exists():

        print(
            "O arquivo de credenciais já existe. "
            "Não será sobrescrito."
        )

        return

    flow = InstalledAppFlow.from_client_secrets_file(
        str(CREDENCIAIS),
        scopes=SCOPES,
        autogenerate_code_verifier=True
    )

    credenciais = flow.run_local_server(
        host="127.0.0.1",
        port=0,
        open_browser=True,
        access_type="offline",
        prompt="consent",
        login_hint="institutoccongenita@gmail.com",
        success_message=(
            "Autorização concluída. "
            "Você pode fechar esta página."
        )
    )

    if not credenciais.refresh_token:

        print(
            "O Google não forneceu um refresh token."
        )

        return

    variaveis = {
        "ICC_GOOGLE_CLIENT_ID":
            credenciais.client_id,

        "ICC_GOOGLE_CLIENT_SECRET":
            credenciais.client_secret,

        "ICC_GOOGLE_REFRESH_TOKEN":
            credenciais.refresh_token
    }

    with ARQUIVO_SAIDA.open(
        "x",
        encoding="utf-8"
    ) as arquivo:

        for nome, valor in variaveis.items():

            arquivo.write(
                f"{nome}={json.dumps(valor)}\n"
            )

    print("Autorização concluída com sucesso.")

    print(
        "Credenciais armazenadas em:",
        ARQUIVO_SAIDA.name
    )

    print(
        "Não compartilhe nem publique esse arquivo."
    )


if __name__ == "__main__":
    main()
