import re
from datetime import timedelta
from zoneinfo import ZoneInfo

from django.utils import timezone
from rest_framework import serializers

from apps.core.serializers import StrictModelSerializer

from .models import (
    HEIGHT_MAX_CM,
    HEIGHT_MIN_CM,
    NAME_MAX,
    NOTES_MAX,
    Allergy,
    BloodType,
    ClinicalHistory,
    ClinicalHistoryKind,
    EmergencyContact,
    HealthCondition,
    HealthProfile,
    HeightRecord,
)
from .selectors import current_height

CLOCK_SKEW = timedelta(minutes=5)
READ_ONLY = ("id", "version", "created_at", "updated_at")
PHONE_CHARS = re.compile(r"^\+?[\d\s().-]+$")


def _owner(serializer):
    return serializer.context["owner"]


def _local_date(owner, moment):
    return timezone.localtime(moment, ZoneInfo(owner.timezone)).date()


def _today(owner):
    return _local_date(owner, timezone.now())


def validate_past_date(owner, value, *, allow_before_birth=False):
    """Datas de eventos do titular: não futuras e, salvo exceção, não anteriores ao nascimento."""
    if value is None:
        return value
    if value > _today(owner):
        raise serializers.ValidationError("A data não pode estar no futuro.")
    if not allow_before_birth and value < owner.birth_date:
        raise serializers.ValidationError("A data não pode ser anterior ao seu nascimento.")
    return value


class HealthProfileSerializer(StrictModelSerializer):
    """Perfil de saúde do titular. Nascimento vem da conta; tipo sanguíneo nunca é deduzido."""

    birth_date = serializers.DateField(source="owner.birth_date", read_only=True)
    current_height_cm = serializers.SerializerMethodField()
    blood_type = serializers.ChoiceField(choices=BloodType.choices, allow_null=True, required=False)
    notes = serializers.CharField(
        max_length=NOTES_MAX, allow_null=True, allow_blank=True, required=False
    )

    class Meta:
        model = HealthProfile
        fields = [
            "id",
            "display_name",
            "birth_date",
            "blood_type",
            "notes",
            "current_height_cm",
            "version",
            "created_at",
            "updated_at",
        ]
        read_only_fields = READ_ONLY
        extra_kwargs = {"display_name": {"max_length": NAME_MAX, "allow_blank": True}}

    def get_current_height_cm(self, profile) -> str | None:
        """Altura vigente hoje (última medida); string decimal com 1 casa, ou null."""
        value = current_height(profile.owner)
        return None if value is None else f"{value:.1f}"


class HeightRecordSerializer(StrictModelSerializer):
    """Medida de altura (cm, 1 casa decimal) válida na data da medição."""

    height_cm = serializers.DecimalField(
        max_digits=4, decimal_places=1, min_value=HEIGHT_MIN_CM, max_value=HEIGHT_MAX_CM
    )

    class Meta:
        model = HeightRecord
        fields = ["id", "measured_at", "height_cm", *READ_ONLY[1:]]
        read_only_fields = READ_ONLY

    def validate_measured_at(self, value):
        owner = _owner(self)
        if value > timezone.now() + CLOCK_SKEW:
            raise serializers.ValidationError("A data da medição não pode estar no futuro.")
        if _local_date(owner, value) < owner.birth_date:
            raise serializers.ValidationError(
                "A data da medição não pode ser anterior ao seu nascimento."
            )
        return value


class HealthConditionSerializer(StrictModelSerializer):
    """Condição de saúde informada pelo titular."""

    notes = serializers.CharField(
        max_length=NOTES_MAX, allow_null=True, allow_blank=True, required=False
    )

    class Meta:
        model = HealthCondition
        fields = ["id", "name", "onset_date", "status", "notes", *READ_ONLY[1:]]
        read_only_fields = READ_ONLY

    def validate_onset_date(self, value):
        return validate_past_date(_owner(self), value)


class AllergySerializer(StrictModelSerializer):
    """Alergia informada pelo titular; o registro não garante segurança."""

    reaction = serializers.CharField(
        max_length=NOTES_MAX, allow_null=True, allow_blank=True, required=False
    )

    class Meta:
        model = Allergy
        fields = ["id", "name", "reaction", "severity", *READ_ONLY[1:]]
        read_only_fields = READ_ONLY


class ClinicalHistorySerializer(StrictModelSerializer):
    """Evento do histórico clínico: cirurgia, histórico familiar, internação ou outro."""

    class Meta:
        model = ClinicalHistory
        fields = ["id", "kind", "description", "event_date", *READ_ONLY[1:]]
        read_only_fields = READ_ONLY

    def validate(self, attrs):
        kind = attrs.get("kind", getattr(self.instance, "kind", None))
        event_date = attrs.get("event_date", getattr(self.instance, "event_date", None))
        try:
            validate_past_date(
                _owner(self),
                event_date,
                allow_before_birth=kind == ClinicalHistoryKind.FAMILY_HISTORY,
            )
        except serializers.ValidationError as exc:
            raise serializers.ValidationError({"event_date": exc.detail}) from exc
        return attrs


class EmergencyContactSerializer(StrictModelSerializer):
    """Contato de emergência (dado de terceiro; no máximo 10 por titular)."""

    class Meta:
        model = EmergencyContact
        fields = ["id", "name", "relationship", "phone", *READ_ONLY[1:]]
        read_only_fields = READ_ONLY

    def validate_phone(self, value):
        digits = re.sub(r"\D", "", value)
        if not PHONE_CHARS.match(value) or not 8 <= len(digits) <= 15:
            raise serializers.ValidationError(
                "Informe um telefone com 8 a 15 dígitos (ex.: +55 11 90000-0000)."
            )
        return value.strip()
