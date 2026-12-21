"""Regras de negócio de contas (RN-02). Views apenas traduzem HTTP para estes serviços."""

import hashlib
import logging
import time

from django.conf import settings
from django.contrib.auth import authenticate
from django.core.cache import cache
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework import status
from rest_framework.exceptions import APIException, Throttled, ValidationError

from . import emails, tokens
from .models import AcceptancePurpose, PrivacyAcceptance, SocialIdentity, User, normalize_email
from .oauth import OAuthError, email_verified, safe_next
from .sessions import revoke_all_sessions, start_session
from .tasks import queue_account_email

logger = logging.getLogger("apps.accounts")

OAUTH_PENDING_KEY = "oauth_pending"
OAUTH_PENDING_TTL_SECONDS = 900


class AccountError(APIException):
    status_code = status.HTTP_400_BAD_REQUEST

    def __init__(self, code: str, message: str, status_code: int | None = None):
        super().__init__(detail=message, code=code)
        if status_code:
            self.status_code = status_code


def registration_closed() -> AccountError:
    return AccountError("registration_closed", "O cadastro está temporariamente fechado.", 403)


def invalid_token() -> AccountError:
    return AccountError("invalid_token", "Link inválido ou expirado. Solicite um novo.")


def _record_acceptances(user: User, version: str) -> None:
    now = timezone.now()
    PrivacyAcceptance.objects.bulk_create(
        [
            PrivacyAcceptance(user=user, document_version=version, purpose=purpose, accepted_at=now)
            for purpose in (AcceptancePurpose.TERMS_PRIVACY, AcceptancePurpose.HEALTH_DATA)
        ]
    )


# --- cadastro -------------------------------------------------------------------------


def register_account(*, email: str, password: str, birth_date, privacy_version: str) -> None:
    """Resposta idêntica para e-mail novo ou existente (anti-enumeração, decisão D2)."""
    if not settings.REGISTRATION_OPEN:
        raise registration_closed()
    email = normalize_email(email)
    existing = User.objects.filter(email=email).first()
    if existing:
        queue_account_email(existing, emails.REGISTRATION_ATTEMPT)
        logger.info("register", extra={"action": "register", "outcome": "existing_email"})
        return
    try:
        with transaction.atomic():
            user = User.objects.create_user(email=email, password=password, birth_date=birth_date)
            _record_acceptances(user, privacy_version)
    except IntegrityError:
        # Corrida com outro cadastro do mesmo e-mail: mesma resposta genérica.
        logger.info("register", extra={"action": "register", "outcome": "race_existing"})
        return
    queue_account_email(user, emails.VERIFY)
    logger.info("register", extra={"action": "register", "outcome": "created"})


def pending_oauth_signup(request) -> dict | None:
    pending = request.session.get(OAUTH_PENDING_KEY)
    if not pending or time.time() - pending.get("ts", 0) > OAUTH_PENDING_TTL_SECONDS:
        request.session.pop(OAUTH_PENDING_KEY, None)
        return None
    return pending


def complete_oauth_signup(request, *, birth_date, privacy_version: str) -> User:
    if not settings.REGISTRATION_OPEN:
        raise registration_closed()
    pending = pending_oauth_signup(request)
    if pending is None:
        raise AccountError("oauth_pending_expired", "A autorização expirou. Entre novamente.")
    try:
        with transaction.atomic():
            user = User.objects.create_user(
                email=pending["email"],
                password=None,
                birth_date=birth_date,
                email_verified_at=timezone.now(),
            )
            SocialIdentity.objects.create(
                user=user, provider=pending["provider"], subject=pending["subject"]
            )
            _record_acceptances(user, privacy_version)
    except IntegrityError as exc:
        raise AccountError(
            "account_exists", "Já existe uma conta com este e-mail. Entre com sua senha.", 409
        ) from exc
    request.session.pop(OAUTH_PENDING_KEY, None)
    start_session(request, user)
    logger.info("register", extra={"action": "register_oauth", "outcome": "created"})
    return user


# --- verificação ----------------------------------------------------------------------


def verify_email(token: str) -> User:
    user = tokens.read_token(token, tokens.VERIFY_EMAIL, settings.EMAIL_VERIFICATION_TTL)
    if user is None:
        raise invalid_token()
    user.email_verified_at = timezone.now()
    user.save(update_fields=["email_verified_at"])
    logger.info("verify_email", extra={"action": "verify_email", "outcome": "verified"})
    return user


def resend_verification(user: User) -> None:
    if user.is_verified:
        raise AccountError("already_verified", "Seu e-mail já está confirmado.")
    queue_account_email(user, emails.VERIFY)


# --- login ----------------------------------------------------------------------------


def _lockout_key(email: str) -> str:
    return "login_failures:" + hashlib.sha256(email.encode()).hexdigest()


def login_with_password(request, *, email: str, password: str) -> User:
    email = normalize_email(email)
    key = _lockout_key(email)
    window = int(settings.LOGIN_LOCKOUT_WINDOW.total_seconds())
    if cache.get(key, 0) >= settings.LOGIN_LOCKOUT_THRESHOLD:
        logger.warning("login", extra={"action": "login", "outcome": "locked"})
        raise Throttled(wait=window)
    # authenticate() executa o hasher mesmo para e-mail inexistente (mitiga timing).
    user = authenticate(request, username=email, password=password)
    if user is None:
        cache.add(key, 0, window)
        cache.incr(key)
        logger.info("login", extra={"action": "login", "outcome": "invalid_credentials"})
        raise AccountError("invalid_credentials", "E-mail ou senha inválidos.")
    cache.delete(key)
    start_session(request, user)
    logger.info("login", extra={"action": "login", "outcome": "success"})
    return user


# --- senha ----------------------------------------------------------------------------


def request_password_reset(email: str) -> None:
    user = User.objects.filter(email=normalize_email(email), is_active=True).first()
    if user is not None:
        queue_account_email(user, emails.PASSWORD_RESET)
    logger.info("password_forgot", extra={"action": "password_forgot", "outcome": "accepted"})


def validate_reset_token(token: str) -> User:
    user = tokens.read_token(token, tokens.PASSWORD_RESET, settings.PASSWORD_RESET_TTL)
    if user is None:
        raise invalid_token()
    return user


def reset_password(user: User, new_password: str) -> User:
    with transaction.atomic():
        user.set_password(new_password)
        fields = ["password"]
        if user.email_verified_at is None:
            user.email_verified_at = timezone.now()
            fields.append("email_verified_at")
        user.save(update_fields=fields)
        revoke_all_sessions(user)
    queue_account_email(user, emails.PASSWORD_CHANGED)
    logger.info("password_reset", extra={"action": "password_reset", "outcome": "changed"})
    return user


# --- OAuth ----------------------------------------------------------------------------


def oauth_login(request, provider_id: str, claims: dict, next_path: str) -> str:
    """Devolve o caminho do frontend para onde redirecionar (regras de vinculação D5)."""

    subject = str(claims["sub"])
    identity = (
        SocialIdentity.objects.select_related("user")
        .filter(provider=provider_id, subject=subject)
        .first()
    )
    if identity is not None:
        if not identity.user.is_active:
            raise OAuthError("account_inactive")
        start_session(request, identity.user)
        return safe_next(next_path)

    email = normalize_email(claims.get("email", ""))
    if not email or not email_verified(claims):
        raise OAuthError("email_not_verified")

    user = User.objects.filter(email=email).first()
    if user is not None:
        if not user.is_active:
            raise OAuthError("account_inactive")
        if not user.is_verified:
            raise OAuthError("account_exists_unverified")
        try:
            SocialIdentity.objects.create(user=user, provider=provider_id, subject=subject)
        except IntegrityError as exc:
            raise OAuthError("provider_already_linked") from exc
        start_session(request, user)
        logger.info("oauth", extra={"action": f"oauth_{provider_id}", "outcome": "linked"})
        return safe_next(next_path)

    if not settings.REGISTRATION_OPEN:
        raise OAuthError("registration_closed")
    request.session[OAUTH_PENDING_KEY] = {
        "provider": provider_id,
        "subject": subject,
        "email": email,
        "ts": time.time(),
    }
    return f"/register?oauth={provider_id}"


def ensure_valid_password(password: str, email: str, field: str) -> None:
    from django.contrib.auth.password_validation import validate_password
    from django.core.exceptions import ValidationError as DjangoValidationError

    try:
        validate_password(password, user=User(email=normalize_email(email)))
    except DjangoValidationError as exc:
        raise ValidationError({field: list(exc.messages)}) from exc
