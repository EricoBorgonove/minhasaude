"""Contratos compartilhados: BaseModel (versão otimista) e get_owned_or_404."""

import pytest
from rest_framework.exceptions import NotFound

from apps.accounts.models import UserSession
from apps.accounts.tests.factories import UserFactory
from apps.core.ownership import get_owned_or_404

pytestmark = pytest.mark.django_db


def test_version_increments_on_update_and_updated_at_moves():
    user = UserFactory()
    first_updated = user.updated_at
    assert user.version == 2  # criação + save da senha pela fábrica
    user.locale = "pt-BR"
    user.save(update_fields=["locale"])
    user.refresh_from_db()
    assert user.version == 3
    assert user.updated_at >= first_updated


def test_get_owned_or_404_hides_foreign_and_invalid_ids():
    owner, intruder = UserFactory(), UserFactory()
    from django.utils import timezone

    record = UserSession.objects.create(
        user=owner,
        session_key_hash="h" * 64,
        device_label="x",
        last_seen_at=timezone.now(),
        expires_at=timezone.now(),
    )
    assert get_owned_or_404(UserSession, owner, record.pk) == record
    for user, pk in ((intruder, record.pk), (owner, "nao-uuid"), (None, record.pk)):
        with pytest.raises(NotFound):
            get_owned_or_404(UserSession, user, pk)


def test_str_of_user_never_contains_email():
    user = UserFactory(email="privado@example.test")
    assert "privado" not in str(user)
