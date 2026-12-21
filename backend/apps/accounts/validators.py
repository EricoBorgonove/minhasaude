import datetime
from zoneinfo import ZoneInfo

from django.conf import settings
from django.utils import timezone
from rest_framework.exceptions import ValidationError

EARLIEST_BIRTH_DATE = datetime.date(1900, 1, 1)


def local_today() -> datetime.date:
    """Data de hoje no fuso padrão dos usuários (maioridade é civil, não UTC)."""
    return timezone.localdate(timezone=ZoneInfo(settings.DEFAULT_USER_TIMEZONE))


def age_on(birth_date: datetime.date, today: datetime.date) -> int:
    # Nascidos em 29/02 completam anos em 01/03 nos anos não bissextos.
    return (
        today.year
        - birth_date.year
        - ((today.month, today.day) < (birth_date.month, birth_date.day))
    )


def validate_adult(birth_date: datetime.date) -> datetime.date:
    today = local_today()
    if birth_date > today:
        raise ValidationError("A data de nascimento não pode estar no futuro.")
    if birth_date < EARLIEST_BIRTH_DATE:
        raise ValidationError("Informe uma data de nascimento válida.")
    if age_on(birth_date, today) < settings.MINIMUM_AGE:
        raise ValidationError(
            f"É necessário ter {settings.MINIMUM_AGE} anos ou mais para criar uma conta."
        )
    return birth_date
