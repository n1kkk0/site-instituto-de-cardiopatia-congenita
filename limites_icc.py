
"""Limites e reserva de envio compartilhados entre instâncias da Vercel."""

import hashlib
import hmac
import ipaddress
import json
import os

from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


# ==========================================
# EXCEÇÕES
# ==========================================

class LimitsUnavailable(Exception):
    pass


# ==========================================
# SCRIPTS REDIS
# ==========================================

RESERVE = """
local previous = redis.call('GET', KEYS[1])

if previous then
    if previous == 'sent:' .. ARGV[1] then
        return 'sent'
    end

    return 'duplicate'
end

if tonumber(redis.call('GET', KEYS[2]) or '0') >= 5 or
   tonumber(redis.call('GET', KEYS[3]) or '0') >= 40 then

    return 'limited'
end

if redis.call('INCR', KEYS[2]) == 1 then
    redis.call('EXPIRE', KEYS[2], 900)
end

if redis.call('INCR', KEYS[3]) == 1 then
    redis.call('EXPIRE', KEYS[3], 3600)
end

redis.call(
    'SET',
    KEYS[1],
    'reserved:' .. ARGV[1],
    'EX',
    86400
)

return 'reserved'
"""


MARK_SENT = """
local previous = redis.call('GET', KEYS[1])

if not previous or
   string.sub(previous, 1, 9) ~= 'reserved:' then

    return 0
end

redis.call(
    'SET',
    KEYS[1],
    'sent:' .. string.sub(previous, 10),
    'EX',
    86400
)

return 1
"""


# ==========================================
# CONFIGURAÇÃO DO UPSTASH
# ==========================================

def config():

    url = os.environ.get(
        "UPSTASH_REDIS_REST_URL",
        ""
    ).strip()

    token = os.environ.get(
        "UPSTASH_REDIS_REST_TOKEN",
        ""
    ).strip()

    parsed = urlsplit(url)

    if (
        parsed.scheme != "https"
        or not (parsed.hostname or "").endswith(".upstash.io")
        or not token
    ):

        print("[REDIS] Configuracao invalida.")

        raise LimitsUnavailable()

    return url, token


# ==========================================
# COMUNICAÇÃO COM O REDIS
# ==========================================

def redis_command(*command):

    url, token = config()

    request = Request(
        url,
        data=json.dumps(command).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        },
        method="POST"
    )

    try:

        with urlopen(
            request,
            timeout=10
        ) as response:

            result = json.load(response)

        if not isinstance(result, dict):
            print("[REDIS] Resposta invalida.")
            raise LimitsUnavailable()

        if "result" not in result:
            print("[REDIS] Resposta sem campo result.")
            raise LimitsUnavailable()

        return result["result"]

    except HTTPError as erro:

        print("[REDIS] Erro HTTP:", erro.code)

        resposta = erro.read().decode(
            "utf-8",
            errors="replace"
        )

        if "WRONGPASS" in resposta.upper():

            print(
                "[REDIS] Token de autenticacao invalido."
            )

        elif "NOAUTH" in resposta.upper():

            print(
                "[REDIS] Autenticacao ausente."
            )

        else:

            print(
                "[REDIS] Outro erro na requisicao."
            )

        raise LimitsUnavailable() from None

    except URLError as erro:

        print("[REDIS] Falha de conexao.")

        print(
            "[REDIS] Tipo:",
            type(erro.reason).__name__
        )

        raise LimitsUnavailable() from None

    except (
        ValueError,
        OSError,
        KeyError,
        TypeError
    ) as erro:

        print(
            "[REDIS] Tipo do erro:",
            type(erro).__name__
        )

        raise LimitsUnavailable() from None


# ==========================================
# RESERVA DE ENVIO
# ==========================================

def reserve(key, form, fields, ip):

    _, token = config()

    try:

        address = ipaddress.ip_address(
            ip.strip()
        )

    except ValueError:

        raise LimitsUnavailable() from None

    if address.version == 4:

        identity = str(address)

    else:

        identity = str(
            ipaddress.ip_network(
                f"{address}/64",
                strict=False
            )
        )

    ip_key = hmac.digest(
        token.encode(),
        identity.encode(),
        hashlib.sha256
    ).hex()

    payload = json.dumps(
        [form, fields],
        sort_keys=True,
        separators=(",", ":")
    )

    digest = hmac.digest(
        token.encode(),
        payload.encode(),
        hashlib.sha256
    ).hex()

    return redis_command(
        "EVAL",
        RESERVE,
        "3",
        f"icc:send:{key}",
        f"icc:ip:{ip_key}",
        "icc:global",
        digest
    )


# ==========================================
# CONFIRMAÇÃO DE ENVIO
# ==========================================

def mark_sent(reservation_key):

    return redis_command(
        "EVAL",
        MARK_SENT,
        "1",
        f"icc:send:{reservation_key}"
    )


def release_rejected(reservation_key):
    release_pending = """
    local previous = redis.call('GET', KEYS[1])
    if not previous or string.sub(previous, 1, 9) ~= 'reserved:' then
        return 0
    end
    return redis.call('DEL', KEYS[1])
    """
    return redis_command("EVAL", release_pending, "1", f"icc:send:{reservation_key}")
