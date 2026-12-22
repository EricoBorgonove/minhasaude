"""Recurso de dados do titular: lista, criação, leitura, edição e exclusão sempre escopadas.

O dono vem da sessão (nunca do payload); objeto alheio ou ID inválido responde 404;
PATCH/DELETE exigem If-Match (D4); POST aceita Idempotency-Key (D5); listas usam cursor.
"""

from django.db import transaction
from rest_framework import serializers, status, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .concurrency import etag, require_version
from .idempotency import idempotent
from .ownership import get_owned_or_404
from .pagination import OpaqueCursorPagination


class OwnedResourceViewSet(viewsets.GenericViewSet):
    model = None
    ordering: tuple[str, ...] = ("-created_at", "-id")
    window_field: str | None = None  # campo filtrado por ?from= (inclusivo) e ?to= (exclusivo)
    lookup_url_kwarg = "id"
    lookup_value_regex = "[^/]+"

    def get_queryset(self):
        return self.model.objects.for_user(self.request.user)

    @property
    def paginator(self):
        if not hasattr(self, "_paginator"):
            self._paginator = OpaqueCursorPagination()
            self._paginator.ordering = self.ordering
        return self._paginator

    def get_serializer_context(self):
        return {**super().get_serializer_context(), "owner": self.request.user}

    def _window(self, queryset):
        if not self.window_field:
            return queryset
        parser = serializers.DateTimeField()
        for param, lookup in (("from", "gte"), ("to", "lt")):
            raw = self.request.query_params.get(param)
            if raw is None:
                continue
            try:
                value = parser.to_internal_value(raw)
            except serializers.ValidationError as exc:
                raise ValidationError({param: exc.detail}) from exc
            queryset = queryset.filter(**{f"{self.window_field}__{lookup}": value})
        return queryset

    def _locked(self, pk):
        return get_owned_or_404(self.get_queryset().select_for_update(), self.request.user, pk)

    def _respond(self, obj, status_code=status.HTTP_200_OK):
        return Response(
            self.get_serializer(obj).data, status=status_code, headers={"ETag": etag(obj.version)}
        )

    def before_create(self, validated_data) -> None:
        """Gancho para limites por titular (ex.: no máximo 10 contatos)."""

    def list(self, request, *args, **kwargs):
        queryset = self._window(self.get_queryset())
        page = self.paginate_queryset(queryset)
        return self.get_paginated_response(self.get_serializer(page, many=True).data)

    def create(self, request, *args, **kwargs):
        def handler():
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            self.before_create(serializer.validated_data)
            obj = serializer.save(owner=request.user)
            return self._respond(obj, status.HTTP_201_CREATED)

        return idempotent(request, handler)

    def retrieve(self, request, *args, **kwargs):
        return self._respond(get_owned_or_404(self.get_queryset(), request.user, kwargs["id"]))

    @transaction.atomic
    def partial_update(self, request, *args, **kwargs):
        obj = self._locked(kwargs["id"])
        require_version(request, obj)
        serializer = self.get_serializer(obj, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        return self._respond(serializer.save())

    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        obj = self._locked(kwargs["id"])
        require_version(request, obj)
        obj.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
