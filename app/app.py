""""Minimal Flask service used as the demo workload for the supply chain pipeline.""""
import os

from flask import Flask, jsonify

app = Flask(__name__)


@app.after_request
def apply_security_headers(response):
    """Apply safe defaults to every API response."""
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/")
def index():
    return jsonify(message="Secure supply chain demo app")


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/version")
def version():
    # The commit SHA is injected at build time (see Dockerfile / workflow).
    return jsonify(commit=os.getenv("GIT_COMMIT", "unknown"))


if __name__ == "__main__":
    # Local development only; the container uses gunicorn.
    app.run(host="127.0.0.1", port=8080)
