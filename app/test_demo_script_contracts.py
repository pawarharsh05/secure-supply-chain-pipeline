"""Fail-fast input validation tests for the Kyverno admission demo."""

import subprocess
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "demo.sh"
OWNER = "pawarharsh05"
DIGEST = "b" * 64
IMAGE = (
    f"ghcr.io/{OWNER}/secure-supply-chain-pipeline/demo-app@sha256:{DIGEST}"
)


def run_demo(*arguments: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["bash", str(SCRIPT), *arguments],
        check=False,
        capture_output=True,
        text=True,
    )


def test_demo_requires_exactly_two_arguments():
    result = run_demo(OWNER)

    assert result.returncode == 2
    assert "Usage:" in result.stderr


def test_demo_rejects_invalid_owner_before_running_kubectl():
    result = run_demo("invalid_owner!", IMAGE)

    assert result.returncode == 2
    assert "Invalid GitHub owner" in result.stderr


def test_demo_rejects_mutable_image_tag_before_running_kubectl():
    result = run_demo(OWNER, f"ghcr.io/{OWNER}/secure-supply-chain-pipeline/demo-app:latest")

    assert result.returncode == 2
    assert "immutable GHCR digest" in result.stderr


def test_demo_rejects_image_from_another_repository():
    wrong_image = f"ghcr.io/{OWNER}/another-repo/demo-app@sha256:{DIGEST}"
    result = run_demo(OWNER, wrong_image)

    assert result.returncode == 2
    assert "immutable GHCR digest" in result.stderr


def test_demo_rejects_malformed_digest():
    malformed_image = (
        f"ghcr.io/{OWNER}/secure-supply-chain-pipeline/demo-app@sha256:abcd"
    )
    result = run_demo(OWNER, malformed_image)

    assert result.returncode == 2
    assert "immutable GHCR digest" in result.stderr
