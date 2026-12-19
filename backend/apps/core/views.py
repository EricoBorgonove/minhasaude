"""Health checks públicos e sem dados privados (AC-01.2).

- live: o processo responde; não toca em dependências.
- ready: o processo pode atender tráfego (PostgreSQL acessível).
"""

import logging

from django.db import connection
from django.db.utils import DatabaseError
from drf_spectacular.utils import OpenApiResponse, extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .exceptions import ServiceUnavailable

logger = logging.getLogger(__name__)

HealthStatus = inline_serializer(
    name="HealthStatus",
    fields={"status": serializers.ChoiceField(choices=["ok"])},
)


class HealthView(APIView):
    authentication_classes = ()
    permission_classes = (AllowAny,)
    http_method_names = ("get", "options")


class LiveView(HealthView):
    @extend_schema(
        operation_id="get_health_live",
        summary="Liveness do processo da API",
        tags=["T01"],
        auth=[],
        responses={200: HealthStatus},
    )
    def get(self, request):
        return Response({"status": "ok"})


class ReadyView(HealthView):
    @extend_schema(
        operation_id="get_health_ready",
        summary="Prontidão da API (PostgreSQL acessível)",
        tags=["T01"],
        auth=[],
        responses={
            200: HealthStatus,
            503: OpenApiResponse(description="Dependência obrigatória indisponível"),
        },
    )
    def get(self, request):
        try:
            connection.ensure_connection()
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
        except DatabaseError:
            logger.warning(
                "readiness_failed", extra={"action": "health_ready", "outcome": "db_unavailable"}
            )
            raise ServiceUnavailable from None
        return Response({"status": "ok"})
