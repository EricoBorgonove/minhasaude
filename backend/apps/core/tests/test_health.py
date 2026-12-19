"""AC-01.2 — health retorna 200 sem dados privados; ready reflete o PostgreSQL."""

import uuid
from unittest import mock

import pytest
from django.db.utils import OperationalError

LIVE = "/api/v1/health/live"
READY = "/api/v1/health/ready"


def test_live_returns_ok_without_database(client):
    with mock.patch("django.db.backends.base.base.BaseDatabaseWrapper.ensure_connection") as conn:
        response = client.get(LIVE)
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    conn.assert_not_called()


@pytest.mark.django_db
def test_ready_returns_ok_when_database_available(client):
    response = client.get(READY)
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ready_returns_503_when_database_unavailable(client):
    with mock.patch(
        "django.db.backends.base.base.BaseDatabaseWrapper.ensure_connection",
        side_effect=OperationalError("connection refused to host db-secret-host"),
    ):
        response = client.get(READY)
    assert response.status_code == 503
    body = response.json()
    assert body["code"] == "service_unavailable"
    assert set(body) == {"code", "message", "request_id"}
    uuid.UUID(body["request_id"])
    # Nenhum detalhe interno (host, driver, exceção) pode vazar.
    raw = response.content.decode()
    assert "db-secret-host" not in raw
    assert "OperationalError" not in raw


@pytest.mark.django_db
@pytest.mark.parametrize("path", [LIVE, READY])
def test_health_exposes_no_private_or_internal_data(client, settings, path):
    response = client.get(path)
    raw = response.content.decode().lower()
    for forbidden in ("version", "database", "postgres", "redis", "host", settings.SECRET_KEY):
        assert forbidden.lower() not in raw
    assert response["Cache-Control"] == "no-store"


@pytest.mark.parametrize("path", [LIVE, READY])
def test_health_rejects_mutating_methods(client, path):
    response = client.post(path)
    assert response.status_code == 405
    assert response.json()["code"] == "method_not_allowed"
