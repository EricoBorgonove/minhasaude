"""Login, sessões revogáveis e isolamento A/B (AC-02.2, AC-02.4)."""

import datetime
import logging

import pytest
from django.urls import include, path
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import UserSession

from .factories import SYNTHETIC_PASSWORD, UserFactory

pytestmark = pytest.mark.django_db


class HealthProbe(APIView):
    """Simula qualquer rota de saúde: usa a permissão padrão do projeto."""

    def get(self, request):
        return Response({"ok": True})


urlpatterns = [
    path("api/v1/", include("config.urls_api")),
    path("api/v1/probe/health", HealthProbe.as_view()),
]


@pytest.fixture
def probe_urls(settings):
    settings.ROOT_URLCONF = __name__


# --- login -------------------------------------------------------------------------


def test_login_returns_me_and_rotates_session_key(browser, user):
    browser.api_get("/auth/providers")
    anonymous_key = browser.cookies.get("sessionid")
    response = browser.login_as(user)
    body = response.json()
    assert body["email"] == user.email
    assert body["email_verified"] is True
    assert "password" not in body
    assert browser.cookies["sessionid"].value != (anonymous_key.value if anonymous_key else None)
    assert browser.cookies["sessionid"]["httponly"]
    assert browser.cookies["sessionid"]["samesite"] == "Lax"


def test_login_is_case_insensitive_on_email(browser, user):
    response = browser.post_json(
        "/auth/login", {"email": user.email.upper(), "password": SYNTHETIC_PASSWORD}
    )
    assert response.status_code == 200


@pytest.mark.parametrize("case", ["wrong_password", "unknown_email", "inactive"])
def test_login_failures_are_indistinguishable(browser, user, case):
    email, password = user.email, SYNTHETIC_PASSWORD
    if case == "wrong_password":
        password = "Outra-Senha-Errada-1!"
    elif case == "unknown_email":
        email = "ninguem@example.test"
    else:
        user.is_active = False
        user.save()
    response = browser.post_json("/auth/login", {"email": email, "password": password})
    assert response.status_code == 400
    assert response.json()["code"] == "invalid_credentials"
    assert response.json()["message"] == "E-mail ou senha inválidos."


def test_login_lockout_after_repeated_failures(browser, user, settings):
    settings.LOGIN_LOCKOUT_THRESHOLD = 3
    for _ in range(3):
        browser.post_json("/auth/login", {"email": user.email, "password": "Errada-Errada-1!"})
    response = browser.post_json(
        "/auth/login", {"email": user.email, "password": SYNTHETIC_PASSWORD}
    )
    assert response.status_code == 429
    assert int(response["Retry-After"]) > 0


def test_login_ip_throttle(browser, user):
    codes = [
        browser.post_json(
            "/auth/login", {"email": f"x{i}@example.test", "password": "y" * 12}
        ).status_code
        for i in range(11)
    ]
    assert codes[-1] == 429
    assert codes[:10] == [400] * 10


def test_login_does_not_log_credentials(browser, user, caplog):
    with caplog.at_level(logging.INFO):
        browser.post_json("/auth/login", {"email": user.email, "password": "Errada-Errada-1!"})
        browser.login_as(user)
    text = "\n".join(r.getMessage() + str(r.__dict__) for r in caplog.records)
    assert user.email not in text
    assert SYNTHETIC_PASSWORD not in text
    assert "Errada-Errada-1!" not in text


# --- AC-02.2: não verificado não acessa saúde ---------------------------------------


def test_unverified_user_can_log_in_but_not_access_health(probe_urls, browser):
    user = UserFactory(unverified=True)
    browser.login_as(user)
    me = browser.api_get("/auth/me")
    assert me.status_code == 200
    assert me.json()["email_verified"] is False
    response = browser.api_get("/probe/health")
    assert response.status_code == 403
    assert response.json()["code"] == "email_not_verified"


def test_verified_user_accesses_health_and_anonymous_gets_401(probe_urls, browser, user):
    assert browser.api_get("/probe/health").status_code == 401
    browser.login_as(user)
    assert browser.api_get("/probe/health").status_code == 200


# --- sessões -----------------------------------------------------------------------


def test_sessions_list_only_own_active_sessions(make_browser, user, other_user):
    a1, a2, b = (
        make_browser(),
        make_browser(user_agent="Mozilla/5.0 (iPhone) Safari/604.1"),
        make_browser(),
    )
    a1.login_as(user)
    a2.login_as(user)
    b.login_as(other_user)
    results = a1.api_get("/auth/sessions").json()["results"]
    assert len(results) == 2
    assert {r["device_label"] for r in results} == {"Chrome em macOS", "Safari em iOS"}
    assert sum(r["current"] for r in results) == 1
    assert set(results[0]) == {
        "id",
        "device_label",
        "created_at",
        "last_seen_at",
        "expires_at",
        "current",
    }


def test_account_boundaries_revoked_session_loses_access_immediately(make_browser, user):
    a, b = make_browser(), make_browser()
    a.login_as(user)
    b.login_as(user)
    b_session = next(s for s in b.api_get("/auth/sessions").json()["results"] if s["current"])
    response = a.post_json(f"/auth/sessions/{b_session['id']}/revoke")
    assert response.status_code == 200
    assert response.json()["revoked_at"]
    assert b.api_get("/auth/me").status_code == 401
    assert a.api_get("/auth/me").status_code == 200


def test_cannot_revoke_session_of_another_user(make_browser, user, other_user):
    a, b = make_browser(), make_browser()
    a.login_as(user)
    b.login_as(other_user)
    b_id = b.api_get("/auth/sessions").json()["results"][0]["id"]
    response = a.post_json(f"/auth/sessions/{b_id}/revoke")
    assert response.status_code == 404
    assert b.api_get("/auth/me").status_code == 200
    assert UserSession.objects.get(pk=b_id).revoked_at is None


@pytest.mark.parametrize("bad_id", ["nao-uuid", "00000000-0000-4000-8000-000000000000"])
def test_revoke_unknown_or_malformed_id_is_404(browser, user, bad_id):
    browser.login_as(user)
    assert browser.post_json(f"/auth/sessions/{bad_id}/revoke").status_code == 404


def test_expired_session_is_rejected(browser, user):
    browser.login_as(user)
    UserSession.objects.update(expires_at=timezone.now() - datetime.timedelta(seconds=1))
    assert browser.api_get("/auth/me").status_code == 401


def test_logout_revokes_session_and_requires_csrf(browser, make_browser, user):
    browser.login_as(user)
    no_csrf = browser.post("/api/v1/auth/logout")
    assert no_csrf.status_code == 403
    assert browser.api_get("/auth/me").status_code == 200
    response = browser.post_json("/auth/logout")
    assert response.status_code == 204
    assert browser.api_get("/auth/me").status_code == 401
    assert UserSession.objects.get().revoked_at is not None


def test_session_endpoints_require_login(browser):
    assert browser.api_get("/auth/sessions").status_code == 401
    assert browser.api_get("/auth/me").status_code == 401
    assert browser.post_json("/auth/logout").status_code == 401


def test_me_sets_csrf_cookie_even_when_anonymous(make_browser):
    client = make_browser()
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401
    assert "csrftoken" in client.cookies


def test_session_record_stores_only_hash(browser, user):
    browser.login_as(user)
    record = UserSession.objects.get()
    assert browser.cookies["sessionid"].value not in record.session_key_hash
    assert len(record.session_key_hash) == 64
