from app import app


def test_health():
    client = app.test_client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_index():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200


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

    for path in ("/", "/health", "/version"):
        response = client.get(path)

        assert response.headers["X-Content-Type-Options"] == "nosniff"
        assert response.headers["Referrer-Policy"] == "no-referrer"
        assert response.headers["Cache-Control"] == "no-store"
