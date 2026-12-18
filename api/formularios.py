"""API dos formulários institucionais do ICC."""

import json
import os

from http.server import BaseHTTPRequestHandler
from uuid import UUID

from validacao_icc import CARE_OPTIONS, ROUTES, valid

from limites_icc import (
    reserve,
    mark_sent,
    release_rejected,
    LimitsUnavailable
)

from email_icc import (
    enviar_email,
    EmailICCError,
    EmailICCIndeterminado
)


# ==========================================
# CONFIGURAÇÕES
# ==========================================

RECIPIENT = "institutoccongenita@gmail.com"

DEFAULT_ORIGIN = (
    "https://icc-instituto-de-cardiopatia-congen.vercel.app"
)

TITLES = {
    "acolhimentos": "Acolhimento",
    "apoiadores": "Faça parte"
}

SUBJECT_TYPES = {
    "acolhimentos": "Novo Acolhimento",
    "apoiadores": "Novo Apoiador"
}

MULTIPLE_FIELDS = {
    "needs",
    "modes",
    "areas",
    "financialModes",
    "partnershipModes"
}

LABELS = {
    "name": "Nome",
    "needs": "Formas de acolhimento solicitadas",
    "city": "Cidade",
    "state": "Estado",
    "email": "E-mail",
    "phone": "Telefone",
    "whatsapp": "WhatsApp",
    "profile": "Perfil",
    "organizationName": "Organização",
    "role": "Cargo ou função",
    "modes": "Formas de contribuição",
    "profession": "Profissão",
    "adult": "Maior de idade",
    "experience": "Experiência",
    "availability": "Disponibilidade",
    "format": "Formato de atuação",
    "areas": "Áreas de interesse",
    "financialModes": "Modalidades de apoio financeiro",
    "materialsDescription": "Descrição dos materiais",
    "partnershipModes": "Modalidades de parceria",
    "website": "Site",
    "motivation": "Motivação",
    "channel": "Canal preferido",
    "contactTime": "Melhor horário para contato",
    "source": "Como conheceu o ICC",
    "privacyNotice": "Ciência do aviso de privacidade",
    "privacyRead": "Aviso de privacidade lido",
    "contactConsent": "Consentimento para contato",
    "updates": "Receber novidades"
}


# ==========================================
# IDENTIFICAÇÃO DO AMBIENTE
# ==========================================

def get_allowed_origins():
    configured = os.environ.get("ICC_SITE_ORIGIN", "").strip().rstrip("/")
    environment = os.environ.get("VERCEL_ENV", "").strip().lower()
    if environment == "preview":
        preview = os.environ.get("VERCEL_URL", "").strip().rstrip("/")
        return {preview if preview.startswith("https://") else f"https://{preview}"} if preview else set()
    if environment == "production" or os.environ.get("VERCEL") == "1":
        origins = {DEFAULT_ORIGIN}
        if configured.startswith("https://"):
            origins.add(configured)
        return origins
    if configured.startswith("http://127.0.0.1:"):
        return {configured}
    return {DEFAULT_ORIGIN, configured} if configured.startswith("https://") else {DEFAULT_ORIGIN}


# ==========================================
# VERIFICAÇÃO DAS CONFIGURAÇÕES
# ==========================================

def forms_enabled():

    return os.environ.get(
        "ICC_FORMS_ENABLED",
        "0"
    ).strip() == "1"


def email_configured():

    required = (
        "BREVO_API_KEY",
        "ICC_EMAIL_FROM",
        "ICC_EMAIL_TO"
    )

    return all(
        os.environ.get(name, "").strip()
        for name in required
    )


# ==========================================
# CONSTRUÇÃO DO E-MAIL
# ==========================================

def make_message(table, key, fields):

    subject = f"ICC | {SUBJECT_TYPES[table]} | Protocolo: {key}"

    lines = [
        "INSTITUTO DE CARDIOPATIA CONGÊNITA",
        "",
        f"Novo cadastro: {TITLES[table]}",
        f"Protocolo: {key}",
        "",
        "========================================",
        "INFORMAÇÕES DO FORMULÁRIO",
        "========================================",
        ""
    ]

    for name, values in fields.items():

        if any(value.strip() for value in values):

            label = LABELS.get(name, name)

            content = ", ".join(CARE_OPTIONS[value] for value in values) if name == "needs" else ", ".join(values)

            lines.append(
                f"{label}: {content}"
            )

    lines.extend([
        "",
        "========================================",
        "",
        "Mensagem gerada automaticamente",
        "pelo site institucional do ICC.",
        "",
        "Informações destinadas exclusivamente",
        "à equipe autorizada do Instituto."
    ])

    body = "\n".join(lines)

    return subject, body


# ==========================================
# API VERCEL
# ==========================================

class handler(BaseHTTPRequestHandler):

    def reply(self, status, body):

        self.send_response(status)

        self.send_header(
            "Content-Type",
            "application/json; charset=utf-8"
        )

        self.send_header(
            "Cache-Control",
            "no-store"
        )

        self.end_headers()

        self.wfile.write(
            json.dumps(
                body,
                ensure_ascii=False
            ).encode("utf-8")
        )

    # ======================================
    # MÉTODOS NÃO PERMITIDOS
    # ======================================

    def do_GET(self):

        return self.reply(
            405,
            {
                "error": "Método não permitido."
            }
        )

    # ======================================
    # RECEBIMENTO DO FORMULÁRIO
    # ======================================

    def do_POST(self):

        allowed_origins = get_allowed_origins()

        request_origin = self.headers.get(
            "Origin",
            ""
        )

        # ----------------------------------
        # Verificar configuração da origem
        # ----------------------------------

        if not allowed_origins:

            return self.reply(
                503,
                {
                    "error": (
                        "O ambiente de envio ainda "
                        "não está configurado."
                    )
                }
            )

        # ----------------------------------
        # Verificar origem da requisição
        # ----------------------------------

        if (
            request_origin not in allowed_origins

            or self.headers.get(
                "Sec-Fetch-Site",
                "same-origin"
            ) != "same-origin"
        ):

            return self.reply(
                403,
                {
                    "error": (
                        "Abra o formulário no "
                        "site oficial do ICC."
                    )
                }
            )

        # ----------------------------------
        # Verificar formato
        # ----------------------------------

        if (
            self.headers.get_content_type()
            != "application/json"
        ):

            return self.reply(
                415,
                {
                    "error": "Formato de envio inválido."
                }
            )

        # ----------------------------------
        # Validar os dados
        # ----------------------------------

        try:

            size = int(
                self.headers.get(
                    "Content-Length",
                    "0"
                )
            )

            if not 0 < size <= 24000:
                raise ValueError()

            request = json.loads(
                self.rfile.read(size)
            )

            if not isinstance(request, dict):
                raise ValueError()

            table, allowed = ROUTES[
                "/api/" + request["form"]
            ]

            key = str(
                UUID(request["id"])
            )

            fields = request["fields"]

            if (
                not isinstance(fields, dict)

                or not fields.keys() <= allowed
            ):

                raise ValueError()

            if not all(

                isinstance(values, list)

                and 0 < len(values) <= 20

                and (
                    name in MULTIPLE_FIELDS
                    or len(values) == 1
                )

                and all(
                    isinstance(value, str)
                    and len(value) <= 1500

                    for value in values
                )

                for name, values in fields.items()

            ):

                raise ValueError()

            if not valid(table, fields):

                raise ValueError()

        except (
            ValueError,
            KeyError,
            TypeError,
            AttributeError
        ):

            return self.reply(
                422,
                {
                    "error": (
                        "Confira os dados obrigatórios "
                        "e o canal de contato."
                    )
                }
            )

        # ----------------------------------
        # Verificar ativação dos formulários
        # ----------------------------------

        if not forms_enabled():

            return self.reply(
                503,
                {
                    "error": (
                        "O envio de formulários "
                        "está temporariamente indisponível."
                    )
                }
            )

        # ----------------------------------
        # Verificar configuração do Brevo
        # ----------------------------------

        if not email_configured():

            return self.reply(
                503,
                {
                    "error": (
                        "O envio por e-mail ainda "
                        "está indisponível no site."
                    )
                }
            )

        # ----------------------------------
        # Proteção contra abuso e duplicação
        # ----------------------------------

        try:

            reservation = reserve(
                key,
                request["form"],
                fields,
                self.headers.get(
                    "x-vercel-forwarded-for",
                    ""
                )
            )

        except LimitsUnavailable:

            return self.reply(
                503,
                {
                    "error": (
                        "O envio por e-mail está "
                        "temporariamente indisponível."
                    )
                }
            )

        # Protocolo anteriormente enviado

        if reservation == "sent":

            return self.reply(
                200,
                {
                    "id": key
                }
            )

        # Limite de requisições atingido

        if reservation == "limited":

            return self.reply(
                429,
                {
                    "error": (
                        "Limite de envios atingido. "
                        "Aguarde alguns minutos."
                    )
                }
            )

        # Tentativa duplicada ou indeterminada

        if reservation != "reserved":

            return self.reply(
                409,
                {
                    "error": (
                        "Este envio já foi tentado. "
                        "Aguarde o retorno antes de reenviar."
                    )
                }
            )

        # ==================================
        # ENVIO PELO BREVO
        # ==================================

        try:

            subject, body = make_message(
                table,
                key,
                fields
            )

            message_id = enviar_email(
                assunto=subject,
                corpo=body
            )

            if (
                not isinstance(message_id, str)
                or not message_id.strip()
            ):

                raise EmailICCIndeterminado(
                    "Identificador não recebido."
                )

        except EmailICCIndeterminado:

            # A reserva permanece ativa.
            # Não repetir automaticamente.

            return self.reply(
                503,
                {
                    "error": (
                        "Não foi possível confirmar "
                        "o envio. Entre em contato "
                        "com o ICC se precisar de retorno."
                    )
                }
            )

        except EmailICCError:
            # O provedor rejeitou a mensagem. Libere o mesmo protocolo para nova tentativa.
            # A contagem do limite de envios permanece.
            try:
                release_rejected(key)
            except LimitsUnavailable:
                pass
            return self.reply(
                503,
                {
                    "error": (
                        "Não foi possível enviar "
                        "o formulário neste momento. "
                        "Entre em contato com o ICC."
                    )
                }
            )

        # ==================================
        # REGISTRAR ENVIO CONFIRMADO
        # ==================================

        try:

            mark_sent(
                reservation_key=key
            )

        except LimitsUnavailable:

            # O Brevo aceitou o envio.
            # A reserva original continua ativa
            # até sua expiração.

            pass

        # ==================================
        # RETORNAR SUCESSO AO FRONT-END
        # ==================================

        return self.reply(
            200,
            {
                "id": key
            }
        )