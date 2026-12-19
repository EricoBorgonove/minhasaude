"""RNF-11 — logs estruturados sem conteúdo sensível."""

import json
import logging

from apps.core.logging import JsonFormatter


def test_request_log_has_route_status_and_no_query_or_body(client, caplog):
    with caplog.at_level(logging.INFO, logger="apps.request"):
        client.get("/api/v1/health/live?email=fulano@example.com&token=abc123")
    records = [r for r in caplog.records if r.name == "apps.request"]
    assert len(records) == 1
    record = records[0]
    assert record.route == "api/v1/health/live"
    assert record.status == 200
    assert record.method == "GET"
    assert isinstance(record.duration_ms, float)
    formatted = JsonFormatter().format(record)
    assert "fulano@example.com" not in formatted
    assert "abc123" not in formatted


def test_unmatched_route_is_not_logged_raw(client, caplog):
    with caplog.at_level(logging.INFO, logger="apps.request"):
        client.get("/api/v1/users/3f1c2b7e-0000-4000-8000-000000000000/secret")
    record = next(r for r in caplog.records if r.name == "apps.request")
    assert record.route == "<unmatched>"
    assert "3f1c2b7e" not in JsonFormatter().format(record)


def test_json_formatter_emits_structured_fields():
    record = logging.LogRecord("apps.test", logging.WARNING, __file__, 1, "evento %s", ("x",), None)
    record.request_id = "rid"
    data = json.loads(JsonFormatter().format(record))
    assert data["level"] == "WARNING"
    assert data["logger"] == "apps.test"
    assert data["message"] == "evento x"
    assert data["request_id"] == "rid"
    assert "timestamp" in data
