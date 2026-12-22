"""Perfil: criação no primeiro acesso, campos opcionais, If-Match e isolamento (AC-03.2 a 4)."""

import json

import pytest

pytestmark = pytest.mark.django_db


def test_first_access_creates_empty_profile_without_invented_data(browser, owner):
    response = browser.api_get("/profile")
    assert response.status_code == 200
    body = response.json()
    assert body["display_name"] == ""
    assert body["blood_type"] is None  # AC-03.2: nunca deduzido
    assert body["notes"] is None
    assert body["birth_date"] == owner.birth_date.isoformat()
    assert body["current_height_cm"] is None
    assert body["version"] == 1
    assert response["ETag"] == '"1"'
    # D1: sem peso até a T05; D6: sem campos internos.
    assert "owner_id" not in body and "owner" not in body
    assert not any("weight" in key for key in body)


def test_profile_access_is_idempotent(browser, owner):
    first = browser.api_get("/profile").json()
    second = browser.api_get("/profile").json()
    assert first["id"] == second["id"]


def test_patch_requires_if_match_and_rejects_stale_version(browser, owner):
    browser.api_get("/profile")
    missing = browser.patch_json("/profile", {"display_name": "Pessoa Sintética"})
    assert missing.status_code == 400
    assert missing.json()["code"] == "if_match_required"

    ok = browser.patch_json("/profile", {"display_name": "Pessoa Sintética"}, version=1)
    assert ok.status_code == 200, ok.content
    assert ok.json()["display_name"] == "Pessoa Sintética"
    assert ok.json()["version"] == 2
    assert ok["ETag"] == '"2"'

    stale = browser.patch_json("/profile", {"display_name": "Outro Nome"}, version=1)
    assert stale.status_code == 409
    assert stale.json()["code"] == "version_conflict"
    assert browser.api_get("/profile").json()["display_name"] == "Pessoa Sintética"


@pytest.mark.parametrize("blood_type", ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-", None])
def test_blood_type_accepts_only_abo_rh_or_empty(browser, owner, blood_type):
    browser.api_get("/profile")
    response = browser.patch_json("/profile", {"blood_type": blood_type}, version=1)
    assert response.status_code == 200, response.content
    assert response.json()["blood_type"] == blood_type


@pytest.mark.parametrize("blood_type", ["Z+", "o+", "AB", "desconhecido", ""])
def test_blood_type_rejects_other_values(browser, owner, blood_type):
    browser.api_get("/profile")
    response = browser.patch_json("/profile", {"blood_type": blood_type}, version=1)
    assert response.status_code == 400
    assert "blood_type" in response.json()["field_errors"]


@pytest.mark.parametrize(
    "field", ["birth_date", "owner_id", "owner", "id", "version", "dependents", "current_height_cm"]
)
def test_server_owned_and_nonexistent_fields_are_rejected(browser, owner, field):
    """Nascimento vem da conta; dono e versão são do servidor; dependentes não existem (AC-03.4)."""
    browser.api_get("/profile")
    response = browser.patch_json("/profile", {field: "x"}, version=1)
    assert response.status_code == 400
    assert field in response.json()["field_errors"]


def test_display_name_and_notes_limits(browser, owner):
    browser.api_get("/profile")
    long_name = browser.patch_json("/profile", {"display_name": "x" * 256}, version=1)
    assert long_name.status_code == 400
    long_notes = browser.patch_json("/profile", {"notes": "x" * 10_001}, version=1)
    assert long_notes.status_code == 400


def test_each_account_sees_only_its_own_profile(browser, owner, intruder):
    browser.api_get("/profile")
    browser.patch_json("/profile", {"display_name": "Titular A", "blood_type": "AB-"}, version=1)
    other = intruder.api_get("/profile").json()
    assert other["display_name"] == ""
    assert other["blood_type"] is None
    assert other["id"] != browser.api_get("/profile").json()["id"]


def test_profile_requires_verified_login(browser, make_browser, db):
    from apps.accounts.tests.factories import UserFactory

    assert browser.api_get("/profile").status_code == 401
    unverified = make_browser()
    unverified.login_as(UserFactory(unverified=True))
    response = unverified.api_get("/profile")
    assert response.status_code == 403
    assert response.json()["code"] == "email_not_verified"


def test_patch_requires_csrf(browser, owner):
    browser.api_get("/profile")
    response = browser.patch(
        "/api/v1/profile",
        json.dumps({"display_name": "x"}),
        content_type="application/json",
        HTTP_IF_MATCH='"1"',
    )
    assert response.status_code == 403
