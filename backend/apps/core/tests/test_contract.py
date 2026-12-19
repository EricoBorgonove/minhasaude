"""Teste de contrato: implementação x docs/api/openapi.json (RNF-08)."""

import json
import os
from pathlib import Path

import jsonschema
import pytest
from django.db.utils import OperationalError
from drf_spectacular.generators import SchemaGenerator

pytestmark = pytest.mark.contract

DEFAULT_CONTRACT = Path(__file__).resolve().parents[4] / "docs" / "api" / "openapi.json"
CONTRACT_PATH = Path(os.environ.get("OPENAPI_CONTRACT_PATH", DEFAULT_CONTRACT))
PREFIX = "/api/v1"
METHODS = {"get", "post", "put", "patch", "delete"}


@pytest.fixture(scope="module")
def contract():
    return json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def generated():
    return SchemaGenerator().get_schema(request=None, public=True)


def implemented_operations(schema):
    for path, item in schema["paths"].items():
        for method in METHODS & set(item):
            yield path.removeprefix(PREFIX), method, item[method]


def resolve(schema_doc, node):
    if "$ref" in node:
        name = node["$ref"].rsplit("/", 1)[-1]
        return {**schema_doc["components"]["schemas"][name], "components": schema_doc["components"]}
    return node


def response_schema(doc, path, method, status):
    content = doc["paths"][path][method]["responses"][str(status)]["content"]
    return resolve(doc, content["application/json"]["schema"])


def test_every_implemented_operation_exists_in_contract(contract, generated):
    ops = list(implemented_operations(generated))
    assert ops, "nenhuma operação gerada"
    for path, method, op in ops:
        assert path in contract["paths"], f"{path} ausente do contrato"
        expected = contract["paths"][path][method]
        assert op["operationId"] == expected["operationId"]
        assert set(op["responses"]) == set(expected["responses"]), path


@pytest.mark.django_db
def test_health_live_response_matches_contract(client, contract):
    body = client.get(f"{PREFIX}/health/live").json()
    jsonschema.validate(body, response_schema(contract, "/health/live", "get", 200))


@pytest.mark.django_db
def test_health_ready_responses_match_contract(client, contract):
    from unittest import mock

    ok = client.get(f"{PREFIX}/health/ready")
    jsonschema.validate(ok.json(), response_schema(contract, "/health/ready", "get", 200))
    with mock.patch(
        "django.db.backends.base.base.BaseDatabaseWrapper.ensure_connection",
        side_effect=OperationalError("down"),
    ):
        fail = client.get(f"{PREFIX}/health/ready")
    assert fail.status_code == 503
    jsonschema.validate(fail.json(), response_schema(contract, "/health/ready", "get", 503))
