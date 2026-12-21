"""Settings por ambiente, gate de cadastro, migrations e Celery."""

import os
import subprocess
import sys
from io import StringIO
from pathlib import Path

import pytest
from django.conf import settings
from django.core.management import call_command

BACKEND_DIR = Path(__file__).resolve().parents[3]

PROD_ENV = {
    "DJANGO_SETTINGS_MODULE": "config.settings.prod",
    "DJANGO_SECRET_KEY": "synthetic-test-key-" + "aB3$xY9#qW7!" * 4,
    "DJANGO_ALLOWED_HOSTS": "saude.example.test",
    "DJANGO_CSRF_TRUSTED_ORIGINS": "https://saude.example.test",
    "DATABASE_URL": "postgres://u:p@localhost:5432/db",
    "REDIS_URL": "redis://localhost:6379/0",
}


def run_django(env_overrides, *args):
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(("DJANGO_", "DATABASE_", "REGISTRATION_"))
    }
    env.update(env_overrides)
    return subprocess.run(
        [sys.executable, "manage.py", *args],
        cwd=BACKEND_DIR,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )


def test_registration_is_closed_by_default():
    """Sem variável de ambiente o cadastro fica fechado; abrir é decisão explícita (ADR-012)."""
    result = run_django(
        {**PROD_ENV, "DJANGO_SETTINGS_MODULE": "config.settings.test"},
        "shell",
        "--no-imports",
        "-c",
        "from django.conf import settings as s\nprint(s.REGISTRATION_OPEN)",
    )
    assert result.stdout.strip() == "False", result.stderr


def test_database_and_timezone_conventions():
    assert settings.DATABASES["default"]["ENGINE"] == "django.db.backends.postgresql"
    assert settings.USE_TZ is True
    assert settings.TIME_ZONE == "UTC"
    assert settings.LANGUAGE_CODE == "pt-br"


def test_custom_user_and_no_django_admin():
    # ADR-008: usuário customizado desde a primeira migration; admin próprio na T27.
    assert settings.AUTH_USER_MODEL == "accounts.User"
    assert "django.contrib.admin" not in settings.INSTALLED_APPS
    assert settings.PASSWORD_HASHERS[0].endswith("Argon2PasswordHasher")


@pytest.mark.parametrize(
    "missing",
    ["DJANGO_SECRET_KEY", "DJANGO_ALLOWED_HOSTS", "DJANGO_CSRF_TRUSTED_ORIGINS"],
)
def test_prod_refuses_to_start_without_required_env(missing):
    env = {k: v for k, v in PROD_ENV.items() if k != missing}
    result = run_django(env, "check")
    assert result.returncode != 0
    assert missing in result.stderr


@pytest.mark.parametrize("weak", ["change-me", "s" * 64, "django-insecure-" + "aB3$xY9#" * 6])
def test_prod_rejects_weak_secret_key(weak):
    result = run_django({**PROD_ENV, "DJANGO_SECRET_KEY": weak}, "check")
    assert result.returncode != 0
    assert "DJANGO_SECRET_KEY" in result.stderr


def test_prod_passes_deploy_checks_and_forces_debug_off():
    result = run_django(
        {**PROD_ENV, "DJANGO_DEBUG": "true"}, "check", "--deploy", "--fail-level", "WARNING"
    )
    assert result.returncode == 0, result.stderr
    shell = run_django(
        {**PROD_ENV, "DJANGO_DEBUG": "true"},
        "shell",
        "--no-imports",
        "-c",
        "from django.conf import settings as s\n"
        "print(s.DEBUG, s.REGISTRATION_OPEN, s.SECURE_SSL_REDIRECT)",
    )
    assert shell.stdout.strip() == "False False True", shell.stderr


def test_prod_has_no_schema_routes():
    result = run_django(
        PROD_ENV,
        "shell",
        "--no-imports",
        "-c",
        "from django.urls import resolve, Resolver404\n"
        "try:\n    resolve('/api/v1/schema/'); print('exposed')\n"
        "except Resolver404:\n    print('hidden')",
    )
    assert result.stdout.strip() == "hidden", result.stderr


@pytest.mark.django_db
def test_no_pending_migrations():
    out = StringIO()
    call_command("makemigrations", "--check", "--dry-run", stdout=out)


def test_celery_uses_redis_and_json_only():
    from config.celery import app

    assert app.conf.broker_url == settings.CELERY_BROKER_URL
    assert app.conf.broker_url.startswith("redis://")
    assert app.conf.task_serializer == "json"
    assert app.conf.accept_content == ["json"]
    assert app.conf.timezone == "UTC"
    assert app.conf.worker_hijack_root_logger is False
