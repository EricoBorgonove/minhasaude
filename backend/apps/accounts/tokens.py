"""Tokens assinados de uso único para verificação de e-mail e redefinição de senha.

O token carrega o ID do usuário e um resumo do estado da conta (senha, e-mail,
verificação, ativo). Qualquer mudança nesse estado invalida tokens anteriores, sem
necessidade de tabela própria.
"""

import hashlib
import hmac

from django.core import signing

from .models import User

VERIFY_EMAIL = "verify_email"
PASSWORD_RESET = "password_reset"  # noqa: S105 - propósito do token, não senha


def _state(user: User) -> str:
    raw = f"{user.pk}|{user.password}|{user.email}|{user.email_verified_at}|{user.is_active}"
    return hashlib.sha256(raw.encode()).hexdigest()[:32]


def make_token(user: User, purpose: str) -> str:
    return signing.dumps(
        {"u": str(user.pk), "s": _state(user)}, salt=f"accounts.{purpose}", compress=True
    )


def read_token(token: str, purpose: str, max_age) -> User | None:
    try:
        data = signing.loads(token, salt=f"accounts.{purpose}", max_age=max_age)
        user = User.objects.get(pk=data["u"], is_active=True)
    except (signing.BadSignature, User.DoesNotExist, KeyError, TypeError, ValueError):
        return None
    if not hmac.compare_digest(str(data.get("s", "")), _state(user)):
        return None
    return user
