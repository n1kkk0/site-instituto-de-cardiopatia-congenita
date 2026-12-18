import os
import json

from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

url = os.environ.get("UPSTASH_REDIS_REST_URL", "").strip()
token = os.environ.get("UPSTASH_REDIS_REST_TOKEN", "").strip()

print("=== DIAGNOSTICO REDIS ===")
print("URL:", url)
print("Tamanho do token:", len(token))

headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json"
}

testes = [
    ("GET", url.rstrip("/") + "/ping", None),
    ("POST", url.rstrip("/") + "/", json.dumps(["PING"]).encode())
]

for metodo, endereco, dados in testes:

    print("\nTestando:", metodo)

    requisicao = Request(
        endereco,
        data=dados,
        headers=headers,
        method=metodo
    )

    try:
        with urlopen(requisicao, timeout=15) as resposta:
            print("HTTP:", resposta.status)
            print("Resposta:", resposta.read().decode())

    except HTTPError as erro:
        corpo = erro.read().decode(errors="replace")

        if token:
            corpo = corpo.replace(token, "[OCULTO]")

        print("HTTP:", erro.code)
        print("Resposta:", corpo)

    except URLError as erro:
        print("Erro de conexao:", type(erro.reason).__name__)