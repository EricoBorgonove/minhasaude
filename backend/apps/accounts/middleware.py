from django.conf import settings
from django.contrib.auth import logout
from django.contrib.auth.models import AnonymousUser
from django.utils import timezone

from .models import UserSession
from .sessions import hash_session_key


class UserSessionMiddleware:
    """Revogação imediata (AC-02.4): toda requisição autenticada precisa de UserSession ativa."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, "user", None)
        if user is not None and user.is_authenticated:
            self._validate(request)
        return self.get_response(request)

    def _validate(self, request):
        key = request.session.session_key
        record = (
            UserSession.objects.filter(session_key_hash=hash_session_key(key)).first()
            if key
            else None
        )
        now = timezone.now()
        if (
            record is None
            or record.user_id != request.user.pk
            or record.revoked_at is not None
            or record.expires_at <= now
        ):
            logout(request)
            request.user = AnonymousUser()
            return
        if now - record.last_seen_at >= settings.SESSION_LAST_SEEN_RESOLUTION:
            UserSession.objects.filter(pk=record.pk).update(last_seen_at=now)
