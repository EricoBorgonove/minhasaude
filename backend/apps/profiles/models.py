"""Perfil e histórico de saúde do titular (T03).

Sem dependentes (AC-03.4); todos os dados de saúde são opcionais (AC-03.3).
"""

from decimal import Decimal

from django.conf import settings
from django.db import models

from apps.core.models import BaseModel
from apps.core.ownership import OwnerScopedQuerySet

HEIGHT_MIN_CM = Decimal("50.0")
HEIGHT_MAX_CM = Decimal("272.0")
NAME_MAX = 255
NOTES_MAX = 10_000
EMERGENCY_CONTACT_LIMIT = 10


class BloodType(models.TextChoices):
    A_POS = "A+", "A+"
    A_NEG = "A-", "A-"
    B_POS = "B+", "B+"
    B_NEG = "B-", "B-"
    AB_POS = "AB+", "AB+"
    AB_NEG = "AB-", "AB-"
    O_POS = "O+", "O+"
    O_NEG = "O-", "O-"


class ConditionStatus(models.TextChoices):
    ACTIVE = "active", "Ativa"
    CONTROLLED = "controlled", "Controlada"
    RESOLVED = "resolved", "Resolvida"


class AllergySeverity(models.TextChoices):
    MILD = "mild", "Leve"
    MODERATE = "moderate", "Moderada"
    SEVERE = "severe", "Grave"


class ClinicalHistoryKind(models.TextChoices):
    SURGERY = "surgery", "Cirurgia"
    FAMILY_HISTORY = "family_history", "Histórico familiar"
    HOSPITALIZATION = "hospitalization", "Internação"
    OTHER = "other", "Outro"


def _owner_fk(related_name):
    return models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.RESTRICT, related_name=related_name
    )


class OwnedModel(BaseModel):
    objects = OwnerScopedQuerySet.as_manager()

    class Meta:
        abstract = True


class HealthProfile(OwnedModel):
    owner = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.RESTRICT, related_name="health_profile"
    )
    display_name = models.CharField(max_length=NAME_MAX, blank=True, default="")
    blood_type = models.CharField(max_length=3, choices=BloodType.choices, null=True, blank=True)
    notes = models.TextField(max_length=NOTES_MAX, null=True, blank=True)

    class Meta:
        db_table = "health_profile"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(blood_type__isnull=True)
                | models.Q(blood_type__in=BloodType.values),
                name="health_profile_blood_type_valid",
            )
        ]

    def __str__(self):
        return f"HealthProfile {self.pk}"


class HeightRecord(OwnedModel):
    owner = _owner_fk("height_records")
    measured_at = models.DateTimeField()
    height_cm = models.DecimalField(max_digits=18, decimal_places=6)

    class Meta:
        db_table = "height_record"
        indexes = [models.Index(fields=["owner", "-measured_at"], name="height_owner_measured_idx")]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(height_cm__gte=HEIGHT_MIN_CM, height_cm__lte=HEIGHT_MAX_CM),
                name="height_record_range",
            )
        ]

    def __str__(self):
        return f"HeightRecord {self.pk}"


class HealthCondition(OwnedModel):
    owner = _owner_fk("health_conditions")
    name = models.CharField(max_length=NAME_MAX)
    onset_date = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=16, choices=ConditionStatus.choices, default=ConditionStatus.ACTIVE
    )
    notes = models.TextField(max_length=NOTES_MAX, null=True, blank=True)

    class Meta:
        db_table = "health_condition"
        indexes = [models.Index(fields=["owner", "-created_at"], name="condition_owner_idx")]

    def __str__(self):
        return f"HealthCondition {self.pk}"


class Allergy(OwnedModel):
    owner = _owner_fk("allergies")
    name = models.CharField(max_length=NAME_MAX)
    reaction = models.TextField(max_length=NOTES_MAX, null=True, blank=True)
    severity = models.CharField(
        max_length=16, choices=AllergySeverity.choices, null=True, blank=True
    )

    class Meta:
        db_table = "allergy"
        indexes = [models.Index(fields=["owner", "-created_at"], name="allergy_owner_idx")]

    def __str__(self):
        return f"Allergy {self.pk}"


class ClinicalHistory(OwnedModel):
    owner = _owner_fk("clinical_history")
    kind = models.CharField(max_length=24, choices=ClinicalHistoryKind.choices)
    description = models.TextField(max_length=NOTES_MAX)
    event_date = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "clinical_history"
        verbose_name_plural = "clinical history"
        indexes = [models.Index(fields=["owner", "-created_at"], name="clinical_owner_idx")]

    def __str__(self):
        return f"ClinicalHistory {self.pk}"


class EmergencyContact(OwnedModel):
    owner = _owner_fk("emergency_contacts")
    name = models.CharField(max_length=NAME_MAX)
    relationship = models.CharField(max_length=100)
    phone = models.CharField(max_length=32)

    class Meta:
        db_table = "emergency_contact"
        indexes = [models.Index(fields=["owner", "-created_at"], name="contact_owner_idx")]

    def __str__(self):
        return f"EmergencyContact {self.pk}"
