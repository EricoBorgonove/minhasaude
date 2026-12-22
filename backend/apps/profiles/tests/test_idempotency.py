"""Idempotency-Key em POST (D5): repetição devolve a resposta original, sem duplicar."""

import datetime
import uuid

import pytest
from django.utils import timezone

from apps.core.models import IdempotencyRecord
from apps.core.tasks import purge_idempotency_records
from apps.profiles.models import Allergy

pytestmark = pytest.mark.django_db
PAYLOAD = {"name": "Alergia sintética", "reaction": None, "severity": None}


def test_same_key_replays_original_response(browser, owner):
    key = uuid.uuid4()
    first = browser.post_json("/allergies", PAYLOAD, idempotency_key=key)
    second = browser.post_json("/allergies", PAYLOAD, idempotency_key=key)
    assert first.status_code == second.status_code == 201
    assert second.json() == first.json()
    assert second["Idempotent-Replayed"] == "true"
    assert Allergy.objects.count() == 1


def test_same_key_with_different_payload_is_conflict(browser, owner):
    key = uuid.uuid4()
    browser.post_json("/allergies", PAYLOAD, idempotency_key=key)
    other = browser.post_json("/allergies", {**PAYLOAD, "name": "Outra"}, idempotency_key=key)
    assert other.status_code == 409
    assert other.json()["code"] == "idempotency_conflict"
    assert Allergy.objects.count() == 1


def test_key_must_be_uuid(browser, owner):
    response = browser.post_json("/allergies", PAYLOAD, idempotency_key="abc")
    assert response.status_code == 400
    assert response.json()["code"] == "idempotency_key_invalid"


def test_without_key_each_post_creates(browser, owner):
    browser.post_json("/allergies", PAYLOAD)
    browser.post_json("/allergies", PAYLOAD)
    assert Allergy.objects.count() == 2


def test_keys_are_scoped_per_account(browser, owner, intruder):
    key = uuid.uuid4()
    mine = browser.post_json("/allergies", PAYLOAD, idempotency_key=key).json()
    theirs = intruder.post_json("/allergies", PAYLOAD, idempotency_key=key)
    assert theirs.status_code == 201
    assert theirs.json()["id"] != mine["id"]
    assert "Idempotent-Replayed" not in theirs


def test_failed_requests_are_not_stored(browser, owner):
    key = uuid.uuid4()
    assert browser.post_json("/allergies", {"name": ""}, idempotency_key=key).status_code == 400
    assert browser.post_json("/allergies", PAYLOAD, idempotency_key=key).status_code == 201
    assert IdempotencyRecord.objects.count() == 1


def test_records_expire_after_24h_and_are_purged(browser, owner):
    key = uuid.uuid4()
    browser.post_json("/allergies", PAYLOAD, idempotency_key=key)
    IdempotencyRecord.objects.update(created_at=timezone.now() - datetime.timedelta(hours=25))
    again = browser.post_json("/allergies", PAYLOAD, idempotency_key=key)
    assert again.status_code == 201
    assert "Idempotent-Replayed" not in again
    assert Allergy.objects.count() == 2

    IdempotencyRecord.objects.update(created_at=timezone.now() - datetime.timedelta(hours=25))
    assert purge_idempotency_records() == 1
    assert IdempotencyRecord.objects.count() == 0
