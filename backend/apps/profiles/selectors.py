"""Leituras escopadas por titular usadas por outros módulos (ex.: IMC na T05)."""

from decimal import Decimal

from django.utils import timezone

from .models import HeightRecord


def height_at(user, at) -> Decimal | None:
    """Altura vigente em `at`: a última medida com measured_at <= at, ou None se não houver."""
    record = (
        HeightRecord.objects.for_user(user)
        .filter(measured_at__lte=at)
        .order_by("-measured_at", "-created_at")
        .values_list("height_cm", flat=True)
        .first()
    )
    return record


def current_height(user) -> Decimal | None:
    return height_at(user, timezone.now())
