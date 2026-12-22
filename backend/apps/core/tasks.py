from celery import shared_task

from .idempotency import purge_expired


@shared_task(name="core.purge_idempotency_records")
def purge_idempotency_records() -> int:
    """Expurgo diário das respostas idempotentes com mais de 24 h (agendado no Celery beat)."""
    return purge_expired()
