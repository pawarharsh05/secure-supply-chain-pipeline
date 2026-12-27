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


