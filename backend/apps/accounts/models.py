"""Contas, identidades sociais, sessões e aceites (docs/database/02-dicionario.md, T02).

Divergência registrada em ADR-012: a senha usa a coluna `password` do Django
(hash Argon2id), não `password_hash`.
"""

from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.db import models
from django.db.models.functions import Lower

from apps.core.models import BaseModel
from apps.core.ownership import owner_scoped_queryset


def normalize_email(email: str) -> str:
    """E-mail canônico (AC-02.1): sem espaços e em minúsculas, inclusive o domínio."""
    return (email or "").strip().lower()


class Role(models.TextChoices):
    USER = "USER", "Usuário"
    SUPPORT = "SUPPORT", "Suporte"
    AUDITOR = "AUDITOR", "Auditor"
    ADMIN = "ADMIN", "Administrador"
    SUPER_ADMIN = "SUPER_ADMIN", "Superadministrador"


class UserManager(BaseUserManager):
    use_in_migrations = True

    def get_by_natural_key(self, username):
        return self.get(email__iexact=normalize_email(username))

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("E-mail obrigatório.")
        user = self.model(email=normalize_email(email), **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user


class User(BaseModel, AbstractBaseUser):
    # Sempre gravado normalizado (save); a constraint Lower(email) protege inserções fora do ORM.
    email = models.EmailField(max_length=254, unique=True)
    birth_date = models.DateField()
    is_active = models.BooleanField(default=True)
    email_verified_at = models.DateTimeField(null=True, blank=True)
    locale = models.CharField(max_length=16, default="pt-BR")
    timezone = models.CharField(max_length=64, default="America/Sao_Paulo")
    role = models.CharField(max_length=16, choices=Role.choices, default=Role.USER)

    objects = UserManager()

    USERNAME_FIELD = "email"
    EMAIL_FIELD = "email"
    REQUIRED_FIELDS = ["birth_date"]

    class Meta:
        db_table = "user"
        constraints = [
            models.UniqueConstraint(Lower("email"), name="user_email_ci_unique"),
        ]

    def save(self, *args, **kwargs):
        self.email = normalize_email(self.email)
        super().save(*args, **kwargs)

    def __str__(self) -> str:  # nunca inclui o e-mail (logs/erros)
        return f"User({self.pk})"

    @property
    def is_verified(self) -> bool:
        return self.email_verified_at is not None


class OAuthProvider(models.TextChoices):
    GOOGLE = "google", "Google"
    APPLE = "apple", "Apple"


class SocialIdentity(BaseModel):
    user = models.ForeignKey(User, on_delete=models.RESTRICT, related_name="social_identities")
    provider = models.CharField(max_length=16, choices=OAuthProvider.choices)
    subject = models.CharField(max_length=255)

    objects = owner_scoped_queryset("user").as_manager()

    class Meta:
        db_table = "social_identity"
        constraints = [
            models.UniqueConstraint(
                fields=["provider", "subject"], name="social_identity_provider_subject_unique"
            ),
            models.UniqueConstraint(
                fields=["user", "provider"], name="social_identity_user_provider_unique"
            ),
        ]


class UserSession(BaseModel):
    user = models.ForeignKey(User, on_delete=models.RESTRICT, related_name="sessions")
    session_key_hash = models.CharField(max_length=64, unique=True)
    device_label = models.CharField(max_length=120)
    last_seen_at = models.DateTimeField()
    expires_at = models.DateTimeField()
    revoked_at = models.DateTimeField(null=True, blank=True)

    objects = owner_scoped_queryset("user").as_manager()

    class Meta:
        db_table = "user_session"
        indexes = [
            models.Index(
                fields=["user", "revoked_at", "expires_at"], name="user_session_active_idx"
            )
        ]


class AcceptancePurpose(models.TextChoices):
    TERMS_PRIVACY = "terms_privacy", "Termos de uso e aviso de privacidade"
    HEALTH_DATA = "health_data", "Tratamento de dados pessoais de saúde"


class PrivacyAcceptance(BaseModel):
    user = models.ForeignKey(User, on_delete=models.RESTRICT, related_name="privacy_acceptances")
    document_version = models.CharField(max_length=32)
    purpose = models.CharField(max_length=32, choices=AcceptancePurpose.choices)
    accepted_at = models.DateTimeField()
    revoked_at = models.DateTimeField(null=True, blank=True)

    objects = owner_scoped_queryset("user").as_manager()

    class Meta:
        db_table = "privacy_acceptance"
