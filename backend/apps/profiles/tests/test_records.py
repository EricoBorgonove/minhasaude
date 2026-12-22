"""Condições, alergias, histórico clínico e contatos: CRUD, isolamento A/B e regras (AC-03.3/4)."""

import uuid

import pytest

pytestmark = pytest.mark.django_db

RESOURCES = {
    "/conditions": (
        {"name": "Condição sintética", "onset_date": "2015-03-01", "notes": "Nota sintética"},
        {"status": "controlled"},
    ),
    "/allergies": (
        {"name": "Alergia sintética", "reaction": "Reação sintética", "severity": "moderate"},
        {"severity": "severe"},
    ),
    "/clinical-history": (
        {"kind": "surgery", "description": "Cirurgia sintética", "event_date": "2010-07-20"},
        {"description": "Descrição revisada"},
    ),
    "/emergency-contacts": (
        {"name": "Contato Sintético", "relationship": "Amiga", "phone": "(11) 90000-0001"},
        {"relationship": "Prima"},
    ),
}
PATHS = list(RESOURCES)


def create(client, path, **overrides):
    payload = {**RESOURCES[path][0], **overrides}
    return client.post_json(path, payload)


@pytest.mark.parametrize("path", PATHS)
def test_crud_happy_path(browser, owner, path):
    created = create(browser, path)
    assert created.status_code == 201, created.content
    body = created.json()
    assert body["version"] == 1
    assert "owner_id" not in body and "owner" not in body
    item = f"{path}/{body['id']}"

    assert browser.api_get(item).json() == body
    assert browser.api_get(path).json()["results"] == [body]

    patch = RESOURCES[path][1]
    edited = browser.patch_json(item, patch, version=1)
    assert edited.status_code == 200, edited.content
    assert edited.json()["version"] == 2
    assert all(edited.json()[k] == v for k, v in patch.items())
    assert edited["ETag"] == '"2"'

    assert browser.delete_json(item, version=2).status_code == 204
    assert browser.api_get(item).status_code == 404


@pytest.mark.parametrize("path", PATHS)
def test_other_account_cannot_read_change_or_delete(browser, owner, intruder, path):
    item = f"{path}/{create(browser, path).json()['id']}"
    assert intruder.api_get(path).json()["results"] == []
    assert intruder.api_get(item).status_code == 404
    assert intruder.patch_json(item, RESOURCES[path][1], version=1).status_code == 404
    assert intruder.delete_json(item, version=1).status_code == 404
    assert browser.api_get(item).json()["version"] == 1


@pytest.mark.parametrize("path", PATHS)
@pytest.mark.parametrize("bad_id", [str(uuid.uuid4()), "nao-e-uuid", "1"])
def test_unknown_or_malformed_id_is_404(browser, owner, path, bad_id):
    assert browser.api_get(f"{path}/{bad_id}").status_code == 404


@pytest.mark.parametrize("path", PATHS)
@pytest.mark.parametrize("forged", ["owner_id", "owner", "id", "version", "created_at"])
def test_server_fields_cannot_be_forged(browser, owner, other_user, path, forged):
    response = create(browser, path, **{forged: str(other_user.pk)})
    assert response.status_code == 400
    assert forged in response.json()["field_errors"]


@pytest.mark.parametrize("path", PATHS)
def test_edit_requires_current_version(browser, owner, path):
    item = f"{path}/{create(browser, path).json()['id']}"
    missing = browser.patch_json(item, RESOURCES[path][1])
    assert missing.status_code == 400
    assert missing.json()["code"] == "if_match_required"
    stale = browser.patch_json(item, RESOURCES[path][1], version=7)
    assert stale.status_code == 409
    assert stale.json()["code"] == "version_conflict"


@pytest.mark.parametrize("path", PATHS)
def test_requires_verified_login(browser, make_browser, path, db):
    from apps.accounts.tests.factories import UserFactory

    assert browser.api_get(path).status_code == 401
    unverified = make_browser()
    unverified.login_as(UserFactory(unverified=True))
    assert unverified.api_get(path).status_code == 403
    assert create(unverified, path).status_code == 403


@pytest.mark.parametrize("path", PATHS)
def test_empty_lists_are_valid(browser, owner, path):
    """AC-03.3: nenhum dado opcional é exigido para usar o perfil."""
    assert browser.api_get(path).json() == {"results": [], "next": None}


# --- Regras específicas -------------------------------------------------------------------


def test_condition_status_defaults_to_active_and_is_validated(browser, owner):
    body = create(browser, "/conditions", onset_date=None, notes=None).json()
    assert body["status"] == "active"
    assert body["onset_date"] is None
    assert create(browser, "/conditions", status="cured").status_code == 400
    assert create(browser, "/conditions", onset_date="2999-01-01").status_code == 400
    assert create(browser, "/conditions", onset_date="1990-05-16").status_code == 400
    assert create(browser, "/conditions", name="").status_code == 400


@pytest.mark.parametrize(("severity", "ok"), [("mild", True), (None, True), ("fatal", False)])
def test_allergy_severity_values(browser, owner, severity, ok):
    response = create(browser, "/allergies", severity=severity)
    assert (response.status_code == 201) is ok


def test_clinical_history_kinds_and_dates(browser, owner):
    for kind in ["surgery", "family_history", "hospitalization", "other"]:
        assert create(browser, "/clinical-history", kind=kind).status_code == 201
    assert create(browser, "/clinical-history", kind="diagnosis").status_code == 400
    assert create(browser, "/clinical-history", description="").status_code == 400
    # Histórico familiar pode ser anterior ao nascimento do titular; cirurgia não.
    family = create(browser, "/clinical-history", kind="family_history", event_date="1970-01-01")
    assert family.status_code == 201
    surgery = create(browser, "/clinical-history", kind="surgery", event_date="1970-01-01")
    assert surgery.status_code == 400
    assert create(browser, "/clinical-history", event_date="2999-01-01").status_code == 400


@pytest.mark.parametrize(
    ("phone", "ok"),
    [
        ("+55 11 90000-0000", True),
        ("(11) 3000-0000", True),
        ("1130000000", True),
        ("1234567", False),
        ("+1234567890123456", False),
        ("telefone", False),
        ("11 9000a0000", False),
    ],
)
def test_emergency_contact_phone(browser, owner, phone, ok):
    assert (create(browser, "/emergency-contacts", phone=phone).status_code == 201) is ok


def test_emergency_contacts_are_limited_to_ten(browser, owner):
    for n in range(10):
        assert create(browser, "/emergency-contacts", name=f"Contato {n}").status_code == 201
    eleventh = create(browser, "/emergency-contacts", name="Contato 11")
    assert eleventh.status_code == 409
    assert eleventh.json()["code"] == "emergency_contact_limit"


def test_clinical_content_is_not_logged(browser, owner, caplog):
    marker = "Conteudo-Clinico-Sintetico-7731"
    create(browser, "/conditions", name=marker, notes=marker)
    assert marker not in caplog.text
