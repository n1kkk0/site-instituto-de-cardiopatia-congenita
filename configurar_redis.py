import os
import getpass

from limites_icc import redis_command, LimitsUnavailable

os.environ["UPSTASH_REDIS_REST_URL"] = (
    "https://magnetic-kingfish-227511.upstash.io"
)

token = getpass.getpass("Cole o token REST do Upstash: ").strip()

os.environ["UPSTASH_REDIS_REST_TOKEN"] = token

print("Quantidade de caracteres:", len(token))

if len(token) < 20:
    print("ERRO: O token esta incompleto.")
    raise SystemExit(1)

try:
    resultado = redis_command("PING")

    print("Resposta do Redis:", resultado)

    if resultado == "PONG":
        print("Conexao estabelecida com sucesso!")

        import runpy

        runpy.run_path(
            "executar_icc_local.py",
            run_name="__main__"
        )

except LimitsUnavailable:
    print("ERRO: Nao foi possivel conectar ao Redis.")