import re

SUPPORT = "profile name city state organizationName role modes profession adult experience availability format areas financialModes materialsDescription partnershipModes website motivation email phone channel source privacyNotice updates"

CARE = "name city state channel whatsapp phone email contactTime privacyRead contactConsent needs"

CARE_OPTIONS = {
    'escuta': 'Acolhimento e escuta emocional',
    'informacao': 'Informações sobre cardiopatias congênitas',
    'orientacao': 'Orientação sobre acesso aos serviços de saúde',
    'direitos': 'Orientação sobre direitos e benefícios',
    'social': 'Apoio social à família',
    'financeiro': 'Auxílio financeiro',
    'deslocamento': 'Orientação sobre auxílio para deslocamento',
    'itens': 'Orientação sobre auxílio com itens básicos',
    'familias': 'Contato com outras famílias',
    'indefinido': 'Ainda não sei qual apoio preciso',
    'outro': 'Outro tipo de apoio',
}

ROUTES = {
    "/api/apoiadores": ("apoiadores", set(SUPPORT.split())),
    "/api/acolhimentos": ("acolhimentos", set(CARE.split())),
}

EMAIL = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")

def valid(table, data):
    def value(name):
        return data.get(name, [""])[0].strip()

    def phone(name):
        return len(re.sub(r"\D", "", value(name))) in (10, 11)

    if (not 2 <= len(value("name")) <= 120 or not 1 <= len(value("city")) <= 80
            or value("state") not in "AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split()):
        return False
    if table == "apoiadores":
        return (
            value("profile") in ("Pessoa física", "Empresa", "Instituição")
            and (value("profile") == "Pessoa física" or value("organizationName"))
            and bool(data.get("modes"))
            and set(data["modes"]) <= {"voluntariado", "financeiro", "materiais", "parceria", "servicos", "divulgacao", "indefinido"}
            and bool(EMAIL.fullmatch(value("email")))
            and value("channel") in ("Email", "Telefone", "WhatsApp")
            and (value("channel") == "Email" and not value("phone") or phone("phone"))
            and value("privacyNotice") == "on"
        )
    return (
        set(data.get("needs", [])) <= CARE_OPTIONS.keys()
        and value("privacyRead") == value("contactConsent") == "on"
        and {"email": lambda: bool(EMAIL.fullmatch(value("email"))),
             "whatsapp": lambda: phone("whatsapp"),
             "phone": lambda: phone("phone")}.get(value("channel"), lambda: False)()
    )