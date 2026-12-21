"""Isolamento por titular (RNF-01): toda leitura de dados do usuário passa por aqui.

O titular vem sempre da sessão autenticada, nunca do payload.
"""

from django.core.exceptions import ValidationError
from django.db import models
from rest_framework.exceptions import NotFound


class OwnerScopedQuerySet(models.QuerySet):
    owner_field = "owner"

    def for_user(self, user):
        if user is None or not getattr(user, "is_authenticated", False):
            return self.none()
        return self.filter(**{self.owner_field: user})


def owner_scoped_queryset(owner_field: str) -> type[OwnerScopedQuerySet]:
    """QuerySet escopado por um campo de titular diferente de `owner` (ex.: `user`)."""
    name = f"OwnerScopedBy{owner_field.title()}QuerySet"
    return type(name, (OwnerScopedQuerySet,), {"owner_field": owner_field})


def get_owned_or_404(queryset_or_model, user, pk):
    """Objeto alheio, inexistente ou com ID inválido responde 404 da mesma forma."""
    if isinstance(queryset_or_model, type):
        queryset = queryset_or_model.objects.all()
    else:
        queryset = queryset_or_model
    try:
        return queryset.for_user(user).get(pk=pk)
    except (queryset.model.DoesNotExist, ValidationError, ValueError) as exc:
        raise NotFound() from exc
