"""Recuperação de senha sem enumeração, token de uso único e revogação de sessões."""

import re

import pytest
from django.core import mail

from apps.accounts.models import UserSession

from .factories import SYNTHETIC_PASSWORD, UserFactory

pytestmark = pytest.mark.django_db
NEW = "Outra-Sintetica-Forte-77!"


def reset_token(message) -> str:
    return re.search(r"token=([A-Za-z0-9_\-:.]+)", message.body).group(1)


def test_forgot_is_identical_for_known_and_unknown_email(
    browser, user, django_capture_on_commit_callbacks
):
    with django_capture_on_commit_callbacks(execute=True):
        known = browser.post_json("/auth/password/forgot", {"email": user.email.upper()})
        unknown = browser.post_json("/auth/password/forgot", {"email": "ninguem@example.test"})
    assert known.status_code == unknown.status_code == 200
    assert known.json() == unknown.json()
    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == [user.email]
    assert "https://saude.example.test/reset-password?token=" in mail.outbox[0].body


def test_forgot_is_throttled_per_email(browser, user, django_capture_on_commit_callbacks):
    codes = []
    for _ in range(4):
        with django_capture_on_commit_callbacks(execute=True):
            codes.append(
                browser.post_json("/auth/password/forgot", {"email": user.email}).status_code
            )
    assert codes == [200, 200, 200, 429]


def test_reset_changes_password_revokes_sessions_and_notifies(
    browser, make_browser, django_capture_on_commit_callbacks
):
    user = UserFactory(unverified=True)
    other_device = make_browser()
    other_device.login_as(user)
    with django_capture_on_commit_callbacks(execute=True):
        browser.post_json("/auth/password/forgot", {"email": user.email})
    token = reset_token(mail.outbox[-1])
    with django_capture_on_commit_callbacks(execute=True):
        response = browser.post_json("/auth/password/reset", {"token": token, "new_password": NEW})
    assert response.status_code == 200
    user.refresh_from_db()
    assert user.check_password(NEW)
    # Redefinir por e-mail comprova a posse do endereço.
    assert user.email_verified_at is not None
    assert other_device.api_get("/auth/me").status_code == 401
    assert not UserSession.objects.filter(user=user, revoked_at__isnull=True).exists()
    assert "senha foi alterada" in mail.outbox[-1].subject.lower()
    # Token de uso único.
    again = browser.post_json(
        "/auth/password/reset", {"token": token, "new_password": "Mais-Uma-Forte-88!"}
    )
    assert again.status_code == 400
    assert again.json()["code"] == "invalid_token"


def test_reset_validates_new_password(browser, user, django_capture_on_commit_callbacks):
    with django_capture_on_commit_callbacks(execute=True):
        browser.post_json("/auth/password/forgot", {"email": user.email})
    token = reset_token(mail.outbox[-1])
    response = browser.post_json("/auth/password/reset", {"token": token, "new_password": "123"})
    assert response.status_code == 400
    assert "new_password" in response.json()["field_errors"]
    user.refresh_from_db()
    assert user.check_password(SYNTHETIC_PASSWORD)


def test_emails_never_contain_health_terms(browser, user, django_capture_on_commit_callbacks):
    with django_capture_on_commit_callbacks(execute=True):
        browser.post_json("/auth/password/forgot", {"email": user.email})
    body = mail.outbox[-1].body.lower()
    for term in ("glicemia", "pressão", "peso", "medicamento", "exame", "diagnóstico"):
        assert term not in body
