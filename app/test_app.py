from app import app


def test_health():
    response = app.test_client().get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_readiness():
    response = app.test_client().get("/ready")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ready"}


def test_index():
    response = app.test_client().get("/")
    assert response.status_code == 200
    assert response.get_json() == {"message": "Secure supply chain demo app"}


def test_version_returns_build_commit(monkeypatch):
    monkeypatch.setenv("GIT_COMMIT", "abc123")
    response = app.test_client().get("/version")

    assert response.status_code == 200
    assert response.get_json() == {"commit": "abc123"}


def test_version_uses_unknown_when_build_metadata_is_missing(monkeypatch):
    monkeypatch.delenv("GIT_COMMIT", raising=False)
    response = app.test_client().get("/version")

    assert response.status_code == 200
    assert response.get_json() == {"commit": "unknown"}


def test_all_routes_return_security_headers():
    client = app.test_client()

    for path in ("/", "/health", "/ready", "/version", "/missing"):
        response = client.get(path)

        assert response.headers["X-Content-Type-Options"] == "nosniff"
        assert response.headers["X-Frame-Options"] == "DENY"
        assert response.headers["Referrer-Policy"] == "no-referrer"
        assert response.headers["Cache-Control"] == "no-store"
        assert response.headers["Content-Security-Policy"] == (
            "default-src 'none'; frame-ancestors 'none'; base-uri 'none'"
        )
        assert response.headers["Cross-Origin-Resource-Policy"] == "same-origin"
        assert response.headers["Cross-Origin-Opener-Policy"] == "same-origin"
        assert response.headers["Permissions-Policy"] == (
            "camera=(), geolocation=(), microphone=(), payment=()"
        )
        assert response.headers["X-Request-ID"]


def test_request_ids_are_generated_per_request_and_not_trusted_from_clients():
    client = app.test_client()
    first = client.get("/", headers={"X-Request-ID": "client-supplied"})
    second = client.get("/health")

    first_id = first.headers["X-Request-ID"]
    second_id = second.headers["X-Request-ID"]

    assert len(first_id) == 32
    assert first_id != "client-supplied"
    assert second_id != first_id


def test_unknown_routes_return_json_404():
    response = app.test_client().get("/does-not-exist")

    assert response.status_code == 404
    assert response.get_json() == {"error": "not_found"}


def test_unsupported_methods_return_json_405():
    response = app.test_client().post("/health")

    assert response.status_code == 405
    assert response.get_json() == {"error": "method_not_allowed"}


def test_internal_server_errors_return_sanitized_json(monkeypatch):
    def fail_with_sensitive_detail():
        raise RuntimeError("database password must not be exposed")

    # Replace an existing view for this test; do not mutate Flask's URL map.
    monkeypatch.setitem(app.view_functions, "index", fail_with_sensitive_detail)

    response = app.test_client().get("/")

    assert response.status_code == 500
    assert response.get_json() == {"error": "internal_server_error"}
    assert "database password must not be exposed" not in response.get_data(as_text=True)
    assert response.headers["X-Request-ID"]


def test_request_log_is_structured_and_contains_correlation_id(caplog):
    import json

    caplog.set_level("INFO", logger="app")
    response = app.test_client().get("/ready")

    records = [
        json.loads(record.getMessage())
        for record in caplog.records
        if record.name == "app" and '"event":"http_request"' in record.getMessage()
    ]

    assert len(records) == 1
    record = records[0]
    assert record["event"] == "http_request"
    assert record["request_id"] == response.headers["X-Request-ID"]
    assert record["method"] == "GET"
    assert record["path"] == "/ready"
    assert record["status_code"] == 200
    assert record["duration_ms"] >= 0


def test_request_log_does_not_include_query_string_or_its_values(caplog):
    caplog.set_level("INFO", logger="app")
    app.test_client().get("/ready?access_token=do-not-log-this")

    request_logs = [
        record.getMessage()
        for record in caplog.records
        if record.name == "app" and '"event":"http_request"' in record.getMessage()
    ]

    assert len(request_logs) == 1
    assert "/ready" in request_logs[0]
    assert "access_token" not in request_logs[0]
    assert "do-not-log-this" not in request_logs[0]
