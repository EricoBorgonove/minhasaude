from django.db import transaction
from drf_spectacular.utils import (
    OpenApiParameter,
    OpenApiResponse,
    extend_schema,
    extend_schema_serializer,
    extend_schema_view,
)
from rest_framework import serializers as drf_serializers
from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.concurrency import etag, require_version
from apps.core.resources import OwnedResourceViewSet

from . import serializers as s
from .models import (
    EMERGENCY_CONTACT_LIMIT,
    Allergy,
    ClinicalHistory,
    EmergencyContact,
    HealthCondition,
    HealthProfile,
    HeightRecord,
)
from .services import ensure_profile

TAGS = ["T03"]
ERROR = OpenApiResponse(description="Erro padronizado")
IF_MATCH = OpenApiParameter(
    "If-Match", str, OpenApiParameter.HEADER, required=True, description='Versão atual, ex.: "3".'
)
IDEMPOTENCY = OpenApiParameter(
    "Idempotency-Key", str, OpenApiParameter.HEADER, required=False, description="UUID opcional."
)
LIST_PARAMS = [
    OpenApiParameter("cursor", str, OpenApiParameter.QUERY, required=False),
    OpenApiParameter("limit", int, OpenApiParameter.QUERY, required=False),
]
WINDOW_PARAMS = [
    OpenApiParameter("from", str, OpenApiParameter.QUERY, required=False),
    OpenApiParameter("to", str, OpenApiParameter.QUERY, required=False),
]


def errors(*codes):
    return dict.fromkeys(codes, ERROR)


class EmergencyContactLimit(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_code = "emergency_contact_limit"
    default_detail = f"Você pode cadastrar no máximo {EMERGENCY_CONTACT_LIMIT} contatos."


class ProfileView(APIView):
    @extend_schema(
        operation_id="get_profile",
        tags=TAGS,
        responses={200: s.HealthProfileSerializer, **errors(401, 403)},
    )
    def get(self, request):
        profile = ensure_profile(request.user)
        return self._respond(profile)

    @extend_schema(
        operation_id="patch_profile",
        tags=TAGS,
        parameters=[IF_MATCH],
        request=s.HealthProfileSerializer,
        responses={200: s.HealthProfileSerializer, **errors(400, 401, 403, 409)},
    )
    @transaction.atomic
    def patch(self, request):
        ensure_profile(request.user)
        profile = HealthProfile.objects.for_user(request.user).select_for_update().get()
        require_version(request, profile)
        serializer = s.HealthProfileSerializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        return self._respond(serializer.save())

    def _respond(self, profile):
        return Response(
            s.HealthProfileSerializer(profile).data, headers={"ETag": etag(profile.version)}
        )


def resource(name: str, model, serializer, *, window: str | None = None, ordering=None):
    """Cria o ViewSet de um recurso do titular com os operationIds do contrato."""
    op = name.replace("-", "_")
    # many=False: a página já é o envelope {results, next}; não embrulhar em array de novo.
    page = extend_schema_serializer(many=False)(
        type(
            f"{model.__name__}PageSerializer",
            (drf_serializers.Serializer,),
            {
                "__doc__": "Página por cursor: `next` é o cursor opaco da próxima página ou null.",
                "results": serializer(many=True),
                "next": drf_serializers.CharField(allow_null=True),
            },
        )
    )
    list_params = LIST_PARAMS + (WINDOW_PARAMS if window else [])
    attrs = {
        "model": model,
        "serializer_class": serializer,
        "window_field": window,
        "ordering": ordering or ("-created_at", "-id"),
    }
    schema = extend_schema_view(
        list=extend_schema(
            operation_id=f"get_{op}",
            tags=TAGS,
            parameters=list_params,
            responses={200: page, **errors(400, 401, 403)},
        ),
        create=extend_schema(
            operation_id=f"post_{op}",
            tags=TAGS,
            parameters=[IDEMPOTENCY],
            responses={201: serializer, **errors(400, 401, 403, 409)},
        ),
        retrieve=extend_schema(
            operation_id=f"get_{op}_id",
            tags=TAGS,
            responses={200: serializer, **errors(401, 403, 404)},
        ),
        partial_update=extend_schema(
            operation_id=f"patch_{op}_id",
            tags=TAGS,
            parameters=[IF_MATCH],
            responses={200: serializer, **errors(400, 401, 403, 404, 409)},
        ),
        destroy=extend_schema(
            operation_id=f"delete_{op}_id",
            tags=TAGS,
            parameters=[IF_MATCH],
            responses={204: None, **errors(400, 401, 403, 404, 409)},
        ),
    )
    return schema(type(f"{model.__name__}ViewSet", (OwnedResourceViewSet,), attrs))


class EmergencyContactViewSet(
    resource("emergency-contacts", EmergencyContact, s.EmergencyContactSerializer)
):
    def before_create(self, validated_data):
        # Trava as linhas do titular para que criações simultâneas não ultrapassem o limite.
        existing = list(self.get_queryset().select_for_update().values_list("pk", flat=True))
        if len(existing) >= EMERGENCY_CONTACT_LIMIT:
            raise EmergencyContactLimit()


HeightRecordViewSet = resource(
    "heights",
    HeightRecord,
    s.HeightRecordSerializer,
    window="measured_at",
    ordering=("-measured_at", "-id"),
)
HealthConditionViewSet = resource("conditions", HealthCondition, s.HealthConditionSerializer)
AllergyViewSet = resource("allergies", Allergy, s.AllergySerializer)
ClinicalHistoryViewSet = resource("clinical-history", ClinicalHistory, s.ClinicalHistorySerializer)
