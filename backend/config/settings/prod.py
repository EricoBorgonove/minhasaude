"""Produção: falha ao iniciar se a configuração de segurança estiver incompleta."""

from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F403
from .base import env

INSECURE_SECRET_MARKERS = ("change-me", "changeme", "dummy", "insecure", "example")


def _require(name: str) -> list[str]:
    values = env.list(name, default=[])
    if not values:
        raise ImproperlyConfigured(f"{name} é obrigatório em produção.")
    return values


SECRET_KEY = env("DJANGO_SECRET_KEY", default="")
if (
    len(SECRET_KEY) < 50
    or len(set(SECRET_KEY)) < 5
    or SECRET_KEY.startswith("django-insecure-")
    or any(m in SECRET_KEY.lower() for m in INSECURE_SECRET_MARKERS)
):
    raise ImproperlyConfigured(
        "DJANGO_SECRET_KEY ausente ou fraca (mínimo 50 caracteres aleatórios)."
    )

DEBUG = False
ENABLE_API_DOCS = False
ALLOWED_HOSTS = _require("DJANGO_ALLOWED_HOSTS")
CSRF_TRUSTED_ORIGINS = _require("DJANGO_CSRF_TRUSTED_ORIGINS")

# TLS termina no Nginx (mesmo origin).
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = True
# Probes internos do Compose chegam por HTTP na rede privada.
SECURE_REDIRECT_EXEMPT = [r"^api/v1/health/"]
SECURE_HSTS_SECONDS = env.int("DJANGO_HSTS_SECONDS", default=31536000)
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = False
SESSION_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_SECURE = True

# security.W021: preload não se aplica a subdomínio (saude.borgonove.com); decisão em ADR-010.
SILENCED_SYSTEM_CHECKS = ["security.W021"]
