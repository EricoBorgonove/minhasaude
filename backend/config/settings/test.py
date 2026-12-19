"""Execução de testes automatizados (PostgreSQL real, nunca SQLite)."""

from .base import *  # noqa: F403

DEBUG = False
ALLOWED_HOSTS = ["testserver", "localhost"]
ENABLE_API_DOCS = False
