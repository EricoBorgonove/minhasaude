"""Base comum dos modelos persistentes: UUID, timestamps UTC e versão otimista."""

import uuid

from django.db import models


class BaseModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    version = models.PositiveIntegerField(default=1)

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        if not self._state.adding:
            self.version += 1
            update_fields = kwargs.get("update_fields")
            if update_fields is not None:
                kwargs["update_fields"] = {*update_fields, "version", "updated_at"}
        super().save(*args, **kwargs)


class IdempotencyRecord(models.Model):
    """Resposta original de um POST com Idempotency-Key (D5/ADR-013), válida por 24 h.

    Guarda o corpo devolvido ao próprio titular; isolado por dono e expurgado diariamente.
    """

    id = models.BigAutoField(primary_key=True)
    owner = models.ForeignKey(
        "accounts.User", on_delete=models.CASCADE, related_name="idempotency_records"
    )
    key = models.UUIDField()
    fingerprint = models.CharField(max_length=64)
    response_status = models.PositiveSmallIntegerField()
    response_body = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "idempotency_record"
        constraints = [
            models.UniqueConstraint(fields=["owner", "key"], name="idempotency_owner_key_unique")
        ]
        indexes = [models.Index(fields=["created_at"], name="idempotency_created_idx")]

    def __str__(self):
        return f"IdempotencyRecord {self.pk}"
