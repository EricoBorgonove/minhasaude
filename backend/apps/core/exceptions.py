"""Formato de erro padrão da API: {code, message, field_errors?, request_id}."""

from django.http import JsonResponse
from rest_framework import exceptions, status
from rest_framework.response import Response
from rest_framework.views import exception_handler

from .request_context import get_request_id

MESSAGES = {
    "not_found": "Recurso não encontrado.",
    "service_unavailable": "Serviço temporariamente indisponível. Tente novamente em instantes.",
    "server_error": "Erro interno. Tente novamente mais tarde.",
}


class ServiceUnavailable(exceptions.APIException):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    default_code = "service_unavailable"
    default_detail = MESSAGES["service_unavailable"]


def error_body(code: str, message: str, field_errors: dict | None = None) -> dict:
    body = {"code": code, "message": message, "request_id": get_request_id()}
    if field_errors:
        body["field_errors"] = field_errors
    return body


def api_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None
    if isinstance(exc, exceptions.ValidationError):
        detail = exc.detail if isinstance(exc.detail, dict) else {"non_field_errors": exc.detail}
        body = error_body("validation_error", "Revise os campos informados.", detail)
    else:
        code = exc.get_codes() if isinstance(exc, exceptions.APIException) else "error"
        code = code if isinstance(code, str) else "error"
        body = error_body(code, str(getattr(exc, "detail", MESSAGES["server_error"])))
    return Response(body, status=response.status_code, headers=_retry_headers(response))


def _retry_headers(response) -> dict:
    return {k: v for k, v in response.items() if k in ("Retry-After", "Allow")}


def not_found_view(request, exception=None):
    return JsonResponse(error_body("not_found", MESSAGES["not_found"]), status=404)


def server_error_view(request):
    return JsonResponse(error_body("server_error", MESSAGES["server_error"]), status=500)
