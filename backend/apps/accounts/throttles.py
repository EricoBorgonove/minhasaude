import hashlib

from rest_framework.throttling import SimpleRateThrottle

from .models import normalize_email


class IPThrottle(SimpleRateThrottle):
    """Limite por IP real (NUM_PROXIES=1: somente o nginx à frente)."""

    def get_cache_key(self, request, view):
        return self.cache_format % {"scope": self.scope, "ident": self.get_ident(request)}


class LoginThrottle(IPThrottle):
    scope = "login"


class RegisterThrottle(IPThrottle):
    scope = "register"


class PasswordForgotThrottle(IPThrottle):
    scope = "password_forgot"


class TokenThrottle(IPThrottle):
    scope = "token"


class OAuthThrottle(IPThrottle):
    scope = "oauth"


class PasswordForgotEmailThrottle(SimpleRateThrottle):
    """Limite por destinatário: evita usar o sistema para inundar uma caixa de e-mail."""

    scope = "password_forgot_email"

    def get_cache_key(self, request, view):
        email = normalize_email(str(request.data.get("email", "")))
        if not email:
            return None
        return self.cache_format % {
            "scope": self.scope,
            "ident": hashlib.sha256(email.encode()).hexdigest(),
        }


class VerifyResendThrottle(SimpleRateThrottle):
    scope = "verify_resend"

    def get_cache_key(self, request, view):
        if not request.user.is_authenticated:
            return None
        return self.cache_format % {"scope": self.scope, "ident": request.user.pk}
