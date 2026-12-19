"""Aplicação Celery. Jobs recebem apenas IDs e revalidam o titular ao executar."""

import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")

app = Celery("minha_saude")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
