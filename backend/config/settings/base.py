"""Configuração comum a todos os ambientes.

Valores sensíveis vêm exclusivamente de variáveis de ambiente (nunca do Git).
"""

from datetime import timedelta
from pathlib import Path

import environ

BASE_DIR = Path(__file__).resolve().parents[2]

env = environ.Env()

SECRET_KEY = env("DJANGO_SECRET_KEY")
DEBUG = env.bool("DJANGO_DEBUG", default=False)
ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS", default=[])
CSRF_TRUSTED_ORIGINS = env.list("DJANGO_CSRF_TRUSTED_ORIGINS", default=[])

# Gate de lançamento (docs/security/01-seguranca-lgpd.md): cadastro público fechado por padrão.
REGISTRATION_OPEN = env.bool("REGISTRATION_OPEN", default=False)

# Sem django.contrib.admin: o painel administrativo é próprio (T27) e não lê dados clínicos.
INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.auth",
    "django.contrib.sessions",
    "rest_framework",
    "drf_spectacular",
    "apps.core",
    "apps.accounts",
    "apps.profiles",
]

MIDDLEWARE = [
    "apps.core.middleware.RequestIdMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "apps.core.middleware.ApiSecurityHeadersMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "apps.accounts.middleware.UserSessionMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "apps.core.middleware.RequestLogMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
TEMPLATES: list[dict] = []

DATABASES = {"default": env.db("DATABASE_URL")}
DATABASES["default"]["CONN_MAX_AGE"] = env.int("DATABASE_CONN_MAX_AGE", default=60)
DATABASES["default"]["CONN_HEALTH_CHECKS"] = True
DATABASES["default"].setdefault("OPTIONS", {})["connect_timeout"] = env.int(
    "DATABASE_CONNECT_TIMEOUT", default=3
)
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- Contas e autenticação (T02) ---
AUTH_USER_MODEL = "accounts.User"
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
]
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
        "OPTIONS": {"user_attributes": ["email"]},
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": 12},
    },
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
MINIMUM_AGE = 18
DEFAULT_USER_TIMEZONE = "America/Sao_Paulo"
# Versão vigente do aviso de privacidade/termos exigida no cadastro
# (texto preliminar até revisão jurídica).
PRIVACY_POLICY_VERSION = env("PRIVACY_POLICY_VERSION", default="2026-12-21-preliminar")
EMAIL_VERIFICATION_TTL = timedelta(hours=24)
PASSWORD_RESET_TTL = timedelta(hours=1)
LOGIN_LOCKOUT_THRESHOLD = 10
LOGIN_LOCKOUT_WINDOW = timedelta(minutes=15)

# Sessão server-side (ADR-002). Expiração absoluta de 7 dias controlada também por UserSession.
SESSION_ENGINE = "django.contrib.sessions.backends.db"
SESSION_COOKIE_NAME = "sessionid"
USER_SESSION_TTL = timedelta(days=7)
SESSION_COOKIE_AGE = int(USER_SESSION_TTL.total_seconds())
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_LAST_SEEN_RESOLUTION = timedelta(minutes=5)

# URL pública (mesmo origin) usada em links de e-mail e redirects OAuth.
PUBLIC_BASE_URL = env("PUBLIC_BASE_URL", default="http://localhost:8080").rstrip("/")

# OAuth/OpenID Connect: provedor sem credenciais fica indisponível (sem login simulado).
GOOGLE_CLIENT_ID = env("GOOGLE_CLIENT_ID", default="")
GOOGLE_CLIENT_SECRET = env("GOOGLE_CLIENT_SECRET", default="")
APPLE_CLIENT_ID = env("APPLE_CLIENT_ID", default="")
APPLE_TEAM_ID = env("APPLE_TEAM_ID", default="")
APPLE_KEY_ID = env("APPLE_KEY_ID", default="")
APPLE_PRIVATE_KEY = env("APPLE_PRIVATE_KEY", default="").replace("\\n", "\n")

# E-mail transacional (Mailu, naoresponda@borgonove.com). Sem SMTP_HOST nada é enviado.
EMAIL_HOST = env("SMTP_HOST", default="")
EMAIL_PORT = int(env("SMTP_PORT", default="") or 465)
EMAIL_HOST_USER = env("SMTP_USER", default="")
EMAIL_HOST_PASSWORD = env("SMTP_PASSWORD", default="")
_smtp_security = env("SMTP_SECURITY", default="ssl").lower()
EMAIL_USE_SSL = _smtp_security == "ssl"
EMAIL_USE_TLS = _smtp_security == "starttls"
EMAIL_TIMEOUT = 15
EMAIL_BACKEND = (
    "django.core.mail.backends.smtp.EmailBackend"
    if EMAIL_HOST
    else "django.core.mail.backends.dummy.EmailBackend"
)
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", default="Minha Saúde <naoresponda@borgonove.com>")

LANGUAGE_CODE = "pt-br"
LANGUAGES = [("pt-br", "Português (Brasil)")]
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

APPEND_SLASH = False

# Cabeçalhos de segurança
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin"
X_FRAME_OPTIONS = "DENY"
CSRF_COOKIE_SAMESITE = "Lax"
# O frontend lê o cookie para enviar X-CSRFToken (padrão Django para SPA same-origin).
CSRF_COOKIE_HTTPONLY = False
CSRF_HEADER_NAME = "HTTP_X_CSRFTOKEN"

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["apps.accounts.authentication.CsrfSessionAuthentication"],
    # Deny-by-default: sessão válida e e-mail verificado; rotas públicas declaram exceção.
    "DEFAULT_PERMISSION_CLASSES": ["apps.core.permissions.IsVerifiedUser"],
    "DEFAULT_THROTTLE_RATES": {
        # Ajustável só para o E2E (mesmo IP para todos os navegadores de teste); padrão 10/min.
        "login": env("THROTTLE_RATE_LOGIN", default="10/min"),
        "register": "10/hour",
        "password_forgot": "10/hour",
        "password_forgot_email": "3/hour",
        "token": "30/hour",
        "verify_resend": "3/hour",
        "oauth": "30/min",
    },
    # Somente o nginx fica à frente do Django.
    "NUM_PROXIES": 1,
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PARSER_CLASSES": ["rest_framework.parsers.JSONParser"],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "EXCEPTION_HANDLER": "apps.core.exceptions.api_exception_handler",
    "COERCE_DECIMAL_TO_STRING": True,
}

SPECTACULAR_SETTINGS = {
    "TITLE": "Minha Saúde — contrato interno",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "SCHEMA_PATH_PREFIX": "/api/v1",
}

REDIS_URL = env("REDIS_URL")
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": REDIS_URL,
        "KEY_PREFIX": "cache",
        "TIMEOUT": 300,
    }
}
CELERY_BROKER_URL = REDIS_URL
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TIMEZONE = "UTC"
CELERY_TASK_ACKS_LATE = True
CELERY_WORKER_HIJACK_ROOT_LOGGER = False
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True
CELERY_BEAT_SCHEDULE = {
    "purge-idempotency-records": {
        "task": "core.purge_idempotency_records",
        "schedule": 24 * 60 * 60,
    },
}

LOG_LEVEL = env("DJANGO_LOG_LEVEL", default="INFO")
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "filters": {"request_id": {"()": "apps.core.logging.RequestIdFilter"}},
    "formatters": {"json": {"()": "apps.core.logging.JsonFormatter"}},
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "json",
            "filters": ["request_id"],
        }
    },
    "root": {"handlers": ["console"], "level": LOG_LEVEL},
    "loggers": {
        # O log padrão do Django inclui o path bruto;
        # o RequestLogMiddleware registra apenas a rota normalizada.
        "django.request": {"level": "ERROR"},
        "django.server": {"handlers": [], "propagate": False},
    },
}
