"""Mensagens transacionais (pt-BR). Nunca incluem dados de saúde."""

from dataclasses import dataclass

from django.conf import settings

from . import tokens
from .models import User

VERIFY = "verify_email"
REGISTRATION_ATTEMPT = "registration_attempt"
PASSWORD_RESET = "password_reset"  # noqa: S105 - tipo de e-mail, não senha
PASSWORD_CHANGED = "password_changed"  # noqa: S105

SIGNATURE = "\n\n—\nMinha Saúde · mensagem automática, não responda.\n"


@dataclass(frozen=True)
class Message:
    subject: str
    body: str


def build_message(kind: str, user: User) -> Message:
    base = settings.PUBLIC_BASE_URL
    if kind == VERIFY:
        link = f"{base}/verify?token={tokens.make_token(user, tokens.VERIFY_EMAIL)}"
        ttl = int(settings.EMAIL_VERIFICATION_TTL.total_seconds() // 3600)
        return Message(
            "Confirme seu e-mail · Minha Saúde",
            "Olá!\n\nPara ativar sua conta, confirme seu e-mail pelo link abaixo "
            f"(válido por {ttl} horas):\n\n{link}"
            "\n\nSe você não criou uma conta, ignore esta mensagem." + SIGNATURE,
        )
    if kind == REGISTRATION_ATTEMPT:
        return Message(
            "Tentativa de cadastro com seu e-mail · Minha Saúde",
            "Olá!\n\nRecebemos uma tentativa de cadastro com este e-mail, que já possui conta."
            f"\n\nSe foi você, entre em {base}/login ou redefina a senha em {base}/forgot-password."
            "\n\nSe não foi você, nenhuma ação é necessária." + SIGNATURE,
        )
    if kind == PASSWORD_RESET:
        link = f"{base}/reset-password?token={tokens.make_token(user, tokens.PASSWORD_RESET)}"
        ttl = int(settings.PASSWORD_RESET_TTL.total_seconds() // 60)
        return Message(
            "Redefinição de senha · Minha Saúde",
            "Olá!\n\nPara criar uma nova senha, use o link abaixo "
            f"(válido por {ttl} minutos):\n\n{link}"
            "\n\nSe você não pediu a redefinição, ignore esta mensagem; "
            "sua senha atual continua valendo." + SIGNATURE,
        )
    if kind == PASSWORD_CHANGED:
        return Message(
            "Sua senha foi alterada · Minha Saúde",
            "Olá!\n\nA senha da sua conta foi alterada e todas as sessões abertas foram encerradas."
            f"\n\nSe não foi você, redefina a senha imediatamente em {base}/forgot-password."
            + SIGNATURE,
        )
    raise ValueError(f"Tipo de e-mail desconhecido: {kind}")
