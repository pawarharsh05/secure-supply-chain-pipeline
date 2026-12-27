import json
import re

import pytest

from app import app


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("get", "/"),
        ("get", "/health"),
        ("get", "/ready"),
        ("get", "/version"),
        ("get", "/missing"),
        ("post", "/health"),
    ],
)
def test_api_responses_use_json_content_type_and_request_id(method, path):
    response = getattr(app.test_client(), method)(path)

    assert response.is_json
    assert response.headers.get("X-Request-ID")


def test_request_ids_are_lowercase_32_character_hex_values():
    response = app.test_client().get("/health")

    assert re.fullmatch(r"[0-9a-f]{32}", response.headers["X-Request-ID"])


def test_request_id_is_not_taken_from_untrusted_client_header():
    response = app.test_client().get(
        "/health",
        headers={"X-Request-ID": "client-controlled-value"},
    )

    assert response.headers["X-Request-ID"] != "client-controlled-value"
    assert re.fullmatch(r"[0-9a-f]{32}", response.headers["X-Request-ID"])


def test_query_string_is_not_written_to_structured_request_logs(caplog):
    caplog.set_level("INFO", logger="app")

    response = app.test_client().get("/health?access_token=do-not-log")

    records = [
        json.loads(record.getMessage())
        for record in caplog.records
        if record.name == "app" and '"event":"http_request"' in record.getMessage()
    ]

    assert response.status_code == 200
    assert len(records) == 1
    assert records[0]["path"] == "/health"
    assert "access_token" not in json.dumps(records[0])
    assert "do-not-log" not in json.dumps(records[0])


@pytest.mark.parametrize(
    ("method", "path", "expected_status"),
    [
        ("get", "/does-not-exist", 404),
        ("post", "/health", 405),
    ],
)
def test_error_responses_keep_json_content_type_and_request_id(
    method, path, expected_status
):
    response = getattr(app.test_client(), method)(path)

    assert response.status_code == expected_status
    assert response.is_json
    assert re.fullmatch(r"[0-9a-f]{32}", response.headers["X-Request-ID"])


def test_version_uses_unknown_when_build_commit_metadata_is_empty(monkeypatch):
    monkeypatch.setenv("GIT_COMMIT", "")

    response = app.test_client().get("/version")

    assert response.status_code == 200
    assert response.get_json() == {"commit": "unknown"}


def test_head_health_response_has_no_body_and_keeps_request_id():
    response = app.test_client().head("/health")

    assert response.status_code == 200
    assert response.data == b""
    assert response.headers.get("X-Request-ID")


@pytest.mark.parametrize(
    ("method", "path", "expected_status"),
    [
        ("get", "/missing?debug=1", 404),
        ("post", "/health", 405),
    ],
)
def test_structured_logs_include_status_and_request_id(
    caplog, method, path, expected_status
):
    caplog.clear()
    caplog.set_level("INFO", logger="app")

    response = getattr(app.test_client(), method)(path)

    records = [
        json.loads(record.getMessage())
        for record in caplog.records
        if record.name == "app" and '"event":"http_request"' in record.getMessage()
    ]

    assert response.status_code == expected_status
    assert len(records) == 1
    assert records[0]["status_code"] == expected_status
    assert records[0]["request_id"] == response.headers["X-Request-ID"]
    assert "?" not in records[0]["path"]


def test_request_ids_are_unique_across_sequential_requests():
    client = app.test_client()
    request_ids = [client.get("/health").headers["X-Request-ID"] for _ in range(5)]
    assert len(set(request_ids)) == 5


def test_structured_request_duration_is_finite_and_non_negative(caplog):
    import math

    caplog.set_level("INFO", logger="app")
    response = app.test_client().get("/ready")
    records = [
        json.loads(record.getMessage())
        for record in caplog.records
        if record.name == "app" and '"event":"http_request"' in record.getMessage()
    ]

    assert response.status_code == 200
    assert len(records) == 1
    duration = records[0]["duration_ms"]
    assert isinstance(duration, (int, float))
    assert math.isfinite(duration)
    assert duration >= 0


def test_successful_request_logs_method_and_path(caplog):
    caplog.set_level("INFO", logger="app")
    response = app.test_client().get("/ready")
    records = [
        json.loads(record.getMessage())
        for record in caplog.records
        if record.name == "app" and '"event":"http_request"' in record.getMessage()
    ]

    assert response.status_code == 200
    assert len(records) == 1
    assert records[0]["method"] == "GET"
    assert records[0]["path"] == "/ready"
    assert records[0]["status_code"] == 200


def test_head_readiness_response_preserves_request_id_without_body():
    response = app.test_client().head("/ready")

    assert response.status_code == 200
    assert response.data == b""
    assert re.fullmatch(r"[0-9a-f]{32}", response.headers["X-Request-ID"])


def test_internal_error_log_uses_response_request_id_and_status(caplog):
    def raise_operational_test_error():
        raise RuntimeError("operational test failure")

    app.add_url_rule(
        "/_test/operational-logging-error",
        endpoint="operational_test_logging_error",
        view_func=raise_operational_test_error,
    )
    caplog.set_level("INFO", logger="app")
    response = app.test_client().get("/_test/operational-logging-error")
    records = [
        json.loads(record.getMessage())
        for record in caplog.records
        if record.name == "app" and '"event":"http_request"' in record.getMessage()
    ]

    assert response.status_code == 500
    assert len(records) == 1
    assert records[0]["status_code"] == 500
    assert records[0]["request_id"] == response.headers["X-Request-ID"]


def test_head_request_logs_path_without_query_string(caplog):
    caplog.set_level("INFO", logger="app")
    response = app.test_client().head("/ready?session_token=private")
    records = [
        json.loads(record.getMessage())
        for record in caplog.records
        if record.name == "app" and '"event":"http_request"' in record.getMessage()
    ]

    assert response.status_code == 200
    assert len(records) == 1
    assert records[0]["method"] == "HEAD"
    assert records[0]["path"] == "/ready"
    assert "session_token" not in json.dumps(records[0])
    assert "private" not in json.dumps(records[0])


