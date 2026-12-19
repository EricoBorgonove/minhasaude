"""Formato de erro padrão, request_id e cabeçalhos de segurança da API."""

import json
import uuid

import pytest

LIVE = "/api/v1/health/live"


def test_unknown_api_route_returns_error_envelope(client):
    response = client.get("/api/v1/does-not-exist")
    assert response.status_code == 404
    body = response.json()
    assert body["code"] == "not_found"
    assert body["message"]
    uuid.UUID(body["request_id"])


def test_error_envelope_request_id_matches_header(client):
    response = client.get("/api/v1/does-not-exist")
    assert response.json()["request_id"] == response["X-Request-ID"]


def test_every_response_carries_generated_request_id(client):
    response = client.get(LIVE)
    uuid.UUID(response["X-Request-ID"])


def test_valid_incoming_request_id_is_preserved(client):
    incoming = str(uuid.uuid4())
    response = client.get(LIVE, HTTP_X_REQUEST_ID=incoming)
    assert response["X-Request-ID"] == incoming


@pytest.mark.parametrize("incoming", ["abc", "x" * 300, "<script>", "1; DROP TABLE"])
def test_invalid_incoming_request_id_is_replaced(client, incoming):
    response = client.get(LIVE, HTTP_X_REQUEST_ID=incoming)
    assert response["X-Request-ID"] != incoming
    uuid.UUID(response["X-Request-ID"])


def test_api_security_headers(client):
    response = client.get(LIVE)
    assert response["X-Content-Type-Options"] == "nosniff"
    assert response["X-Frame-Options"] == "DENY"
    assert response["Referrer-Policy"] == "same-origin"
    assert response["Content-Security-Policy"] == "default-src 'none'; frame-ancestors 'none'"
    assert response["Cache-Control"] == "no-store"


def test_api_renders_json_only(client):
    response = client.get(LIVE, HTTP_ACCEPT="text/html")
    assert response["Content-Type"].startswith("application/json")


def test_validation_error_uses_field_errors_envelope(rf):
    from rest_framework.exceptions import ValidationError

    from apps.core.exceptions import api_exception_handler

    response = api_exception_handler(ValidationError({"email": ["Informe um e-mail válido."]}), {})
    assert response.status_code == 400
    assert response.data["code"] == "validation_error"
    assert response.data["field_errors"] == {"email": ["Informe um e-mail válido."]}


def test_non_dict_validation_error_goes_to_non_field_errors():
    from rest_framework.exceptions import ValidationError

    from apps.core.exceptions import api_exception_handler

    response = api_exception_handler(ValidationError(["Período inválido."]), {})
    assert response.data["field_errors"] == {"non_field_errors": ["Período inválido."]}


def test_throttled_keeps_retry_after_header():
    from rest_framework.exceptions import Throttled

    from apps.core.exceptions import api_exception_handler

    response = api_exception_handler(Throttled(wait=30), {})
    assert response.status_code == 429
    assert response.data["code"] == "throttled"
    assert response["Retry-After"] == "30"


def test_server_error_view_hides_details(rf):
    from apps.core.exceptions import server_error_view

    response = server_error_view(rf.get("/api/v1/x"))
    assert response.status_code == 500
    assert json.loads(response.content)["code"] == "server_error"
