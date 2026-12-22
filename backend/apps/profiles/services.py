from django.db import IntegrityError, transaction

from .models import HealthProfile


def ensure_profile(user) -> HealthProfile:
    """Perfil criado no primeiro acesso (um por titular; seguro contra requisições simultâneas)."""
    profile = HealthProfile.objects.for_user(user).first()
    if profile:
        return profile
    try:
        with transaction.atomic():
            return HealthProfile.objects.create(owner=user)
    except IntegrityError:
        return HealthProfile.objects.for_user(user).get()
