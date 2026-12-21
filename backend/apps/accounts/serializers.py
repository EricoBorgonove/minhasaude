from django.conf import settings
from rest_framework import serializers

from apps.core.serializers import StrictSerializer

from .models import UserSession
from .validators import validate_adult


class RegisterSerializer(StrictSerializer):
    email = serializers.EmailField(max_length=254, required=False)
    password = serializers.CharField(
        write_only=True, required=False, trim_whitespace=False, max_length=128
    )
    birth_date = serializers.DateField()
    privacy_version = serializers.CharField(max_length=32)
    health_data_consent = serializers.BooleanField()

    def validate_birth_date(self, value):
        return validate_adult(value)

    def validate_privacy_version(self, value):
        if value != settings.PRIVACY_POLICY_VERSION:
            raise serializers.ValidationError("Aceite a versão vigente do aviso de privacidade.")
        return value

    def validate_health_data_consent(self, value):
        if value is not True:
            raise serializers.ValidationError(
                "O consentimento para tratar dados de saúde é obrigatório."
            )
        return value


class TokenSerializer(StrictSerializer):
    token = serializers.CharField(max_length=512)


class LoginSerializer(StrictSerializer):
    email = serializers.CharField(max_length=254)
    password = serializers.CharField(trim_whitespace=False, max_length=128)


class EmailSerializer(StrictSerializer):
    email = serializers.EmailField(max_length=254)


class PasswordResetSerializer(StrictSerializer):
    token = serializers.CharField(max_length=512)
    new_password = serializers.CharField(trim_whitespace=False, max_length=128)


class MeSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    email = serializers.EmailField()
    email_verified = serializers.BooleanField(source="is_verified")
    birth_date = serializers.DateField()
    locale = serializers.CharField()
    timezone = serializers.CharField()
    role = serializers.CharField()
    has_password = serializers.SerializerMethodField()
    providers = serializers.SerializerMethodField()

    def get_has_password(self, user) -> bool:
        return user.has_usable_password()

    def get_providers(self, user) -> list[str]:
        return sorted(user.social_identities.values_list("provider", flat=True))


class UserSessionSerializer(serializers.ModelSerializer):
    current = serializers.SerializerMethodField()

    class Meta:
        model = UserSession
        fields = ["id", "device_label", "created_at", "last_seen_at", "expires_at", "current"]

    def get_current(self, record) -> bool:
        return record.pk == self.context.get("current_id")


class SessionPageSerializer(serializers.Serializer):
    results = UserSessionSerializer(many=True)
    next = serializers.CharField(allow_null=True)


class OAuthCallbackFormSerializer(serializers.Serializer):
    """Corpo form_post enviado pelo provedor (Apple) ao callback; apenas documentação."""

    code = serializers.CharField(required=False)
    state = serializers.CharField()
    error = serializers.CharField(required=False)
    user = serializers.CharField(required=False)


class RevokedSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserSession
        fields = ["id", "revoked_at"]


class StatusSerializer(serializers.Serializer):
    status = serializers.CharField()
    message = serializers.CharField(required=False)


class ProviderSerializer(serializers.Serializer):
    id = serializers.CharField()
    available = serializers.BooleanField()


class ProvidersSerializer(serializers.Serializer):
    providers = ProviderSerializer(many=True)
    registration_open = serializers.BooleanField()
    privacy_version = serializers.CharField()


class PendingOAuthSerializer(serializers.Serializer):
    provider = serializers.CharField()
    email = serializers.EmailField()
