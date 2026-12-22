"""Altura histórica (AC-03.1) e teste focal obrigatório `test_profile_height_history`."""

import datetime
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.profiles.selectors import height_at

pytestmark = pytest.mark.django_db


def post_height(client, measured_at, height_cm, **extra):
    return client.post_json(
        "/heights", {"measured_at": measured_at, "height_cm": height_cm}, **extra
    )


def test_profile_height_history(browser, owner, intruder):
    """Especificação: 170 cm e 175 cm em datas diferentes; consulta anterior à segunda → 170;
    outra conta não vê contatos."""
    assert post_height(browser, "2020-01-10T12:00:00Z", "170.0").status_code == 201
    assert post_height(browser, "2024-03-05T12:00:00Z", "175.0").status_code == 201

    at = datetime.datetime(2023, 6, 1, tzinfo=datetime.UTC)
    assert height_at(owner, at) == Decimal("170")
    assert height_at(owner, datetime.datetime(2019, 1, 1, tzinfo=datetime.UTC)) is None
    assert height_at(owner, timezone.now()) == Decimal("175")
    assert browser.api_get("/profile").json()["current_height_cm"] == "175.0"

    contact = browser.post_json(
        "/emergency-contacts",
        {"name": "Contato Sintético", "relationship": "Irmã", "phone": "+55 11 90000-0000"},
    )
    assert contact.status_code == 201
    assert intruder.api_get("/emergency-contacts").json()["results"] == []
    assert intruder.api_get(f"/emergency-contacts/{contact.json()['id']}").status_code == 404


def test_height_at_ignores_other_accounts(owner, other_user, browser, intruder):
    post_height(intruder, "2021-01-01T12:00:00Z", "190.0")
    assert height_at(owner, timezone.now()) is None


def test_height_is_decimal_string_with_one_decimal(browser, owner):
    response = post_height(browser, "2022-02-02T10:00:00Z", "168.5")
    assert response.status_code == 201
    body = response.json()
    assert body["height_cm"] == "168.5"
    assert "owner_id" not in body
    assert body["version"] == 1


@pytest.mark.parametrize(
    ("measured_at", "height_cm", "field"),
    [
        ("2022-01-01T12:00:00Z", "49.9", "height_cm"),
        ("2022-01-01T12:00:00Z", "272.1", "height_cm"),
        ("2022-01-01T12:00:00Z", "170.25", "height_cm"),
        ("2022-01-01T12:00:00Z", "abc", "height_cm"),
        ("2022-01-01T12:00:00Z", "-170", "height_cm"),
        ("2999-01-01T12:00:00Z", "170.0", "measured_at"),  # futuro
        ("1990-05-16T12:00:00Z", "170.0", "measured_at"),  # antes do nascimento (1990-05-17)
        ("ontem", "170.0", "measured_at"),
    ],
)
def test_height_must_be_valid_on_measurement_date(browser, owner, measured_at, height_cm, field):
    response = post_height(browser, measured_at, height_cm)
    assert response.status_code == 400
    assert field in response.json()["field_errors"]


def test_height_boundaries_are_accepted(browser, owner):
    assert post_height(browser, "1990-05-17T15:00:00Z", "50.0").status_code == 201
    assert post_height(browser, "2000-01-01T12:00:00Z", "272.0").status_code == 201


def test_list_is_newest_first_with_from_to_and_cursor(browser, owner):
    for day, cm in [("2021-01-01", "160.0"), ("2022-01-01", "165.0"), ("2023-01-01", "170.0")]:
        post_height(browser, f"{day}T12:00:00Z", cm)
    listed = browser.api_get("/heights").json()
    assert [r["height_cm"] for r in listed["results"]] == ["170.0", "165.0", "160.0"]
    assert listed["next"] is None

    window = browser.api_get(
        "/heights", data={"from": "2022-01-01T12:00:00Z", "to": "2023-01-01T12:00:00Z"}
    ).json()
    assert [r["height_cm"] for r in window["results"]] == ["165.0"]  # from inclusivo, to exclusivo

    page1 = browser.api_get("/heights", data={"limit": 2}).json()
    assert len(page1["results"]) == 2 and page1["next"]
    page2 = browser.api_get("/heights", data={"limit": 2, "cursor": page1["next"]}).json()
    assert [r["height_cm"] for r in page2["results"]] == ["160.0"]
    assert page2["next"] is None


@pytest.mark.parametrize("params", [{"limit": 101}, {"limit": 0}, {"limit": "x"}, {"from": "x"}])
def test_invalid_list_parameters(browser, owner, params):
    response = browser.api_get("/heights", data=params)
    assert response.status_code == 400


def test_edit_and_delete_height_with_version(browser, owner):
    created = post_height(browser, "2022-02-02T10:00:00Z", "168.5").json()
    path = f"/heights/{created['id']}"
    edited = browser.patch_json(path, {"height_cm": "169.0"}, version=1)
    assert edited.status_code == 200
    assert edited.json()["height_cm"] == "169.0"
    assert browser.delete_json(path, version=1).status_code == 409
    assert browser.delete_json(path).status_code == 400
    assert browser.delete_json(path, version=2).status_code == 204
    assert browser.api_get(path).status_code == 404


def test_patch_revalidates_against_birth_date(browser, owner):
    created = post_height(browser, "2022-02-02T10:00:00Z", "168.5").json()
    response = browser.patch_json(
        f"/heights/{created['id']}", {"measured_at": "1980-01-01T00:00:00Z"}, version=1
    )
    assert response.status_code == 400
    assert "measured_at" in response.json()["field_errors"]
