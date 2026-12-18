
import os
import json

from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


BREVO_URL = "https://api.brevo.com/v3/smtp/email"

EMAIL_ICC = "institutoccongenita@gmail.com"

TIMEOUT = 15


class EmailICCError(Exception):
    """Falha confirmada no envio."""
    pass


class EmailICCIndeterminado(EmailICCError):
    """Não foi possível confirmar o resultado."""
    pass


def obter_variavel(nome):

    valor = os.environ.get(nome, "").strip()

    if not valor:
        raise EmailICCError(
            f"Variável de ambiente ausente: {nome}"
        )

    return valor


def enviar_email(assunto, corpo):

    api_key = obter_variavel("BREVO_API_KEY")

    remetente = obter_variavel("ICC_EMAIL_FROM")
    destinatario = obter_variavel("ICC_EMAIL_TO")

    if destinatario.lower() != EMAIL_ICC.lower():
        raise EmailICCError(
            "Destinatário institucional inválido."
        )

    payload = {
        "sender": {
            "name": "Instituto de Cardiopatia Congênita",
            "email": remetente
        },

        "to": [
            {
                "email": destinatario,
                "name": "Equipe ICC"
            }
        ],

        "subject": assunto,
        "textContent": corpo
    }

    requisicao = Request(
        BREVO_URL,
        data=json.dumps(
            payload,
            ensure_ascii=False
        ).encode("utf-8"),

        headers={
            "api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "application/json"
        },

        method="POST"
    )

    try:

        with urlopen(
            requisicao,
            timeout=TIMEOUT
        ) as resposta:

            status = resposta.status

            resultado = json.loads(
                resposta.read().decode("utf-8")
            )

    except HTTPError as erro:

        if erro.code >= 500 or erro.code == 408:
            raise EmailICCIndeterminado(
                "Resultado do envio indeterminado."
            ) from None

        raise EmailICCError(
            f"Brevo rejeitou o envio: HTTP {erro.code}"
        ) from None

    except (
        URLError,
        OSError,
        ValueError
    ):

        raise EmailICCIndeterminado(
            "Não foi possível confirmar o envio."
        ) from None

    if status != 201:
        raise EmailICCIndeterminado(
            "Status inesperado do provedor."
        )

    if not isinstance(resultado, dict):
        raise EmailICCIndeterminado(
            "Resposta inválida do Brevo."
        )

    mensagem_id = resultado.get("messageId")

    if (
        not isinstance(mensagem_id, str)
        or not mensagem_id.strip()
    ):

        raise EmailICCIndeterminado(
            "Identificador da mensagem não recebido."
        )

    return mensagem_id
