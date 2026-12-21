"""RF-02/RN-02: cadastro 18+, e-mail único normalizado, verificação e anti-enumeração."""

import datetime
import re
from unittest import mock

import pytest
from django.core import mail
from django.db import IntegrityError

from apps.accounts.models import AcceptancePurpose, PrivacyAcceptance, User

from .factories import UserFactory

pytestmark = pytest.mark.django_db

TODAY = datetime.date(2026, 12, 19)
STRONG = "Sintetica-Forte-2026!"


def payload(**overrides):
    data = {
        "email": "nova.pessoa@example.test",
        "password": STRONG,
        "birth_date": "1990-01-01",
        "privacy_version": "2026-12-21-preliminar",
        "health_data_consent": True,
    }
    data.update(overrides)
    return data


@pytest.fixture(autouse=True)
def _fixed_today():
    with mock.patch("apps.accounts.validators.local_today", return_value=TODAY):
        yield


@pytest.fixture(autouse=True)
def _open_registration(settings):
    settings.REGISTRATION_OPEN = True
    settings.PRIVACY_POLICY_VERSION = "2026-12-21-preliminar"


def token_from(message) -> str:
    match = re.search(r"token=([A-Za-z0-9_\-:.]+)", message.body)
    assert match, message.body
    return match.group(1)


# --- test_account_boundaries (tarefa T02) ------------------------------------------


@pytest.mark.parametrize(
    ("birth_date", "accepted"),
    [
        ("2009-12-20", False),  # literal da especificação
        ("2008-12-20", False),  # véspera dos 18 anos
        ("2008-12-19", True),  # completa 18 anos hoje
        ("2026-12-20", False),  # futuro
        ("1899-12-31", False),  # implausível
    ],
)
def test_account_boundaries_age(browser, birth_date, accepted, django_capture_on_commit_callbacks):
    with django_capture_on_commit_callbacks(execute=True):
        response = browser.post_json("/auth/register", payload(birth_date=birth_date))
    if accepted:
        assert response.status_code == 200, response.content
        assert User.objects.count() == 1
    else:
        assert response.status_code == 400
        assert "birth_date" in response.json()["field_errors"]
        assert User.objects.count() == 0


@pytest.mark.parametrize(("today", "accepted"), [((2026, 2, 28), False), ((2026, 3, 1), True)])
def test_leap_day_birthday(browser, today, accepted):
    with mock.patch("apps.accounts.validators.local_today", return_value=datetime.date(*today)):
        response = browser.post_json("/auth/register", payload(birth_date="2008-02-29"))
    assert (response.status_code == 200) is accepted


def test_account_boundaries_duplicate_email_any_casing(browser, django_capture_on_commit_callbacks):
    with django_capture_on_commit_callbacks(execute=True):
        first = browser.post_json("/auth/register", payload(email="Fulana@Example.TEST"))
    mail.outbox.clear()
    with django_capture_on_commit_callbacks(execute=True):
        second = browser.post_json("/auth/register", payload(email="  fulana@example.test "))
    assert first.status_code == second.status_code == 200
    # Anti-enumeração (D2): mesma resposta, nenhuma segunda conta, aviso ao titular.
    assert first.json() == second.json()
    assert User.objects.count() == 1
    assert User.objects.get().email == "fulana@example.test"
    assert len(mail.outbox) == 1
    assert "tentativa de cadastro" in mail.outbox[0].subject.lower()


def test_database_rejects_case_variant_duplicates():
    UserFactory(email="caso@example.test")
    with pytest.raises(IntegrityError):
        User.objects.create(email="CASO@EXAMPLE.TEST", birth_date=datetime.date(1990, 1, 1))


# --- cadastro ----------------------------------------------------------------------


def test_register_creates_unverified_user_with_two_separate_acceptances(
    browser, django_capture_on_commit_callbacks
):
    with django_capture_on_commit_callbacks(execute=True):
        response = browser.post_json("/auth/register", payload())
    assert response.status_code == 200
    user = User.objects.get()
    assert user.email_verified_at is None
    assert user.role == "USER"
    assert user.password.startswith("argon2$argon2id$")
    purposes = set(PrivacyAcceptance.objects.filter(user=user).values_list("purpose", flat=True))
    assert purposes == {AcceptancePurpose.TERMS_PRIVACY, AcceptancePurpose.HEALTH_DATA}
    assert len(mail.outbox) == 1
    message = mail.outbox[0]
    assert message.to == ["nova.pessoa@example.test"]
    assert "https://saude.example.test/verify?token=" in message.body
    assert message.from_email == "Minha Saúde <naoresponda@borgonove.com>"


def test_register_does_not_log_in(browser):
    browser.post_json("/auth/register", payload())
    assert browser.api_get("/auth/me").status_code == 401


@pytest.mark.parametrize(
    ("override", "field"),
    [
        ({"password": "curta"}, "password"),
        ({"password": "123456789012345"}, "password"),
        ({"password": "nova.pessoa@example.test"}, "password"),
        ({"privacy_version": "2020-01-01"}, "privacy_version"),
        ({"health_data_consent": False}, "health_data_consent"),
        ({"email": "invalido"}, "email"),
    ],
)
def test_register_validation_errors_are_per_field_and_atomic(browser, override, field):
    response = browser.post_json("/auth/register", payload(**override))
    assert response.status_code == 400
    assert field in response.json()["field_errors"]
    assert User.objects.count() == 0
    assert PrivacyAcceptance.objects.count() == 0


def test_register_requires_password_without_oauth(browser):
    data = payload()
    data.pop("password")
    response = browser.post_json("/auth/register", data)
    assert response.status_code == 400
    assert "password" in response.json()["field_errors"]


@pytest.mark.parametrize(
    "forged", [{"role": "ADMIN"}, {"email_verified_at": "2026-01-01T00:00:00Z"}, {"id": "x"}]
)
def test_register_rejects_forged_server_fields(browser, forged):
    response = browser.post_json("/auth/register", payload(**forged))
    assert response.status_code == 400
    assert User.objects.count() == 0


def test_register_closed_returns_403(browser, settings):
    settings.REGISTRATION_OPEN = False
    response = browser.post_json("/auth/register", payload())
    assert response.status_code == 403
    assert response.json()["code"] == "registration_closed"
    assert User.objects.count() == 0


def test_register_without_csrf_has_no_effect(make_browser):
    client = make_browser()
    response = client.post("/api/v1/auth/register", payload(), format="json")
    assert response.status_code == 403
    assert response.json()["code"] == "csrf_failed"
    assert User.objects.count() == 0


# --- verificação de e-mail ---------------------------------------------------------


def register_and_get_token(browser, capture) -> str:
    with capture(execute=True):
        browser.post_json("/auth/register", payload())
    return token_from(mail.outbox[-1])


def test_verify_email_marks_verified_and_token_is_single_use(
    browser, django_capture_on_commit_callbacks
):
    token = register_and_get_token(browser, django_capture_on_commit_callbacks)
    response = browser.post_json("/auth/verify-email", {"token": token})
    assert response.status_code == 200
    assert User.objects.get().email_verified_at is not None
    again = browser.post_json("/auth/verify-email", {"token": token})
    assert again.status_code == 400
    assert again.json()["code"] == "invalid_token"


@pytest.mark.parametrize("mutate", [lambda t: t[:-2] + "xx", lambda t: "abc", lambda t: t + "a"])
def test_verify_email_rejects_tampered_token(browser, django_capture_on_commit_callbacks, mutate):
    token = register_and_get_token(browser, django_capture_on_commit_callbacks)
    response = browser.post_json("/auth/verify-email", {"token": mutate(token)})
    assert response.status_code == 400
    assert User.objects.get().email_verified_at is None


def test_verify_email_rejects_expired_token(browser, settings, django_capture_on_commit_callbacks):
    token = register_and_get_token(browser, django_capture_on_commit_callbacks)
    settings.EMAIL_VERIFICATION_TTL = datetime.timedelta(seconds=-1)
    response = browser.post_json("/auth/verify-email", {"token": token})
    assert response.status_code == 400
    assert response.json()["code"] == "invalid_token"


def test_password_reset_token_is_not_a_verification_token(
    browser, django_capture_on_commit_callbacks
):
    user = UserFactory(unverified=True)
    with django_capture_on_commit_callbacks(execute=True):
        browser.post_json("/auth/password/forgot", {"email": user.email})
    reset_token = token_from(mail.outbox[-1])
    response = browser.post_json("/auth/verify-email", {"token": reset_token})
    assert response.status_code == 400


def test_resend_verification_for_logged_unverified_user(
    browser, django_capture_on_commit_callbacks
):
    user = UserFactory(unverified=True)
    browser.login_as(user)
    with django_capture_on_commit_callbacks(execute=True):
        response = browser.post_json("/auth/verify-email/resend")
    assert response.status_code == 200
    assert len(mail.outbox) == 1


def test_resend_is_throttled(browser, django_capture_on_commit_callbacks):
    browser.login_as(UserFactory(unverified=True))
    codes = []
    for _ in range(4):
        with django_capture_on_commit_callbacks(execute=True):
            codes.append(browser.post_json("/auth/verify-email/resend").status_code)
    assert codes == [200, 200, 200, 429]


def test_resend_rejects_verified_and_anonymous(browser, user):
    assert browser.post_json("/auth/verify-email/resend").status_code == 401
    browser.login_as(user)
    response = browser.post_json("/auth/verify-email/resend")
    assert response.status_code == 400
    assert response.json()["code"] == "already_verified"
