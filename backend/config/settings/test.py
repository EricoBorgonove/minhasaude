"""Execução de testes automatizados (PostgreSQL real, nunca SQLite)."""

from .base import *  # noqa: F403

DEBUG = False
ALLOWED_HOSTS = ["testserver", "localhost"]
ENABLE_API_DOCS = False

# Testes sem Redis: cache local, tarefas Celery síncronas, e-mails em memória.
CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
PUBLIC_BASE_URL = "https://saude.example.test"
