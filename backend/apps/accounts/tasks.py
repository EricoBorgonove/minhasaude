import logging
import smtplib

from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction

from .emails import build_message
from .models import User

logger = logging.getLogger(__name__)


@shared_task(
    autoretry_for=(smtplib.SMTPException, OSError),
    retry_backoff=True,
    retry_backoff_max=600,
    max_retries=5,
)
def send_account_email(user_id: str, kind: str) -> None:
    """Recebe só o ID: revalida a conta ao executar e gera o token neste momento."""
    user = User.objects.filter(pk=user_id, is_active=True).first()
    if user is None:
        logger.info("account_email_skipped", extra={"action": kind, "outcome": "user_unavailable"})
        return
    message = build_message(kind, user)
    send_mail(message.subject, message.body, settings.DEFAULT_FROM_EMAIL, [user.email])
    logger.info("account_email_sent", extra={"action": kind, "outcome": "sent"})


def queue_account_email(user: User, kind: str) -> None:
    user_id = str(user.pk)
    transaction.on_commit(lambda: send_account_email.delay(user_id, kind))
