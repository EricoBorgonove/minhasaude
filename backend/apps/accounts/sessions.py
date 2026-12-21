"""Ciclo de vida das sessões (ADR-002, AC-02.4)."""

import hashlib

from django.conf import settings
from django.contrib.auth import login, logout
from django.utils import timezone

from apps.core.ownership import get_owned_or_404

from .device import device_label
from .models import User, UserSession

SESSION_RECORD_KEY = "_user_session_id"
AUTH_BACKEND = "django.contrib.auth.backends.ModelBackend"


def hash_session_key(session_key: str) -> str:
    return hashlib.sha256(session_key.encode()).hexdigest()


def start_session(request, user: User) -> UserSession:
    """Login com rotação da chave de sessão (anti-fixação) e registro revogável."""
    login(request, user, backend=AUTH_BACKEND)
    request.session.set_expiry(int(settings.USER_SESSION_TTL.total_seconds()))
    request.session.save()
    now = timezone.now()
    record = UserSession.objects.create(
        user=user,
        session_key_hash=hash_session_key(request.session.session_key),
        device_label=device_label(request.headers.get("User-Agent")),
        last_seen_at=now,
        expires_at=now + settings.USER_SESSION_TTL,
    )
    request.session[SESSION_RECORD_KEY] = str(record.pk)
    return record


def current_record(request) -> UserSession | None:
    key = request.session.session_key
    if not key:
        return None
    return UserSession.objects.filter(session_key_hash=hash_session_key(key)).first()


def end_session(request) -> None:
    record = current_record(request)
    if record and record.revoked_at is None:
        record.revoked_at = timezone.now()
        record.save(update_fields=["revoked_at"])
    logout(request)


def active_sessions(user: User):
    return (
        UserSession.objects.for_user(user)
        .filter(revoked_at__isnull=True, expires_at__gt=timezone.now())
        .order_by("-last_seen_at")
    )


def revoke_session(user: User, session_id) -> UserSession:
    record = get_owned_or_404(UserSession, user, session_id)
    if record.revoked_at is None:
        record.revoked_at = timezone.now()
        record.save(update_fields=["revoked_at"])
    return record


def revoke_all_sessions(user: User) -> int:
    return (
        UserSession.objects.for_user(user)
        .filter(revoked_at__isnull=True)
        .update(revoked_at=timezone.now())
    )
