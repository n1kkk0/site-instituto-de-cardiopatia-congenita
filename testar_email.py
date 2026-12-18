
from email_icc import (
    enviar_email,
    EmailICCError,
    EmailICCIndeterminado
)


def main():

    assunto = "[TESTE] Sistema de Formulários ICC"

    corpo = """
    TESTE DE INTEGRAÇÃO DO ICC

    Esta mensagem contém apenas dados fictícios.

    Nome: Usuário de Teste
    Origem: Sistema de Formulários ICC
    Provedor: Brevo

    Nenhum cadastro real foi realizado.
    """

    try:

        mensagem_id = enviar_email(
            assunto,
            corpo
        )

        print("=" * 45)
        print("EMAIL ACEITO PELO BREVO")
        print("=" * 45)

        print("ID:", mensagem_id)

        print(
            "Confira a caixa de entrada "
            "do email institucional."
        )

    except EmailICCIndeterminado as erro:

        print("ENVIO NÃO CONFIRMADO")
        print(erro)

    except EmailICCError as erro:

        print("ERRO NO ENVIO")
        print(erro)


if __name__ == "__main__":
    main()
