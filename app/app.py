"""Minimal Flask service used as the demo workload for the supply chain pipeline."""
import json
import os
import time
from uuid import uuid4

from flask import Flask, g, jsonify, request

app = Flask(__name__)


@app.before_request
def assign_request_id():
    """Generate a server-owned correlation ID for every request."""
    g.request_id = uuid4().hex
    g.request_started_at = time.perf_counter()


@app.after_request
def apply_security_headers(response):
    """Apply safe defaults and a correlation ID to every API response."""
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"
    response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'; base-uri 'none'"
    response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
    response.headers["Permissions-Policy"] = (
        "camera=(), geolocation=(), microphone=(), payment=()"
    )
    response.headers["X-Request-ID"] = g.request_id
    app.logger.info(
        json.dumps(
            {
                "event": "http_request",
                "request_id": g.request_id,
                "method": request.method,
                "path": request.path,
                "status_code": response.status_code,
                "duration_ms": round((time.perf_counter() - g.request_started_at) * 1000, 2),
            },
            separators=(",", ":"),
        )
    )
    return response


@app.errorhandler(404)
def not_found(_error):
    """Return a predictable JSON response for unknown routes."""
    return jsonify(error="not_found"), 404


@app.errorhandler(405)
def method_not_allowed(_error):
    """Return a predictable JSON response for unsupported methods."""
    return jsonify(error="method_not_allowed"), 405


@app.errorhandler(500)
def internal_server_error(_error):
    """Return a sanitized JSON response for unexpected server failures."""
    return jsonify(error="internal_server_error"), 500


@app.get("/")
def index():
    return jsonify(message="Secure supply chain demo app")


@app.get("/health")
def health():
    """Liveness endpoint: the process can serve HTTP requests."""
    return jsonify(status="ok")


@app.get("/ready")
def readiness():
    """Readiness endpoint for traffic routing in Kubernetes."""
    return jsonify(status="ready")


@app.get("/version")
def version():
    # The commit SHA is injected at build time (see Dockerfile / workflow).
    return jsonify(commit=os.getenv("GIT_COMMIT") or "unknown")


if __name__ == "__main__":
    # Local development only; the container uses gunicorn.
    app.run(host="127.0.0.1", port=8080)
