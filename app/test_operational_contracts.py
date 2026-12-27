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


