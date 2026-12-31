"""Tests for fail-fast validation in the release verification script."""

import os
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "verify-release.sh"
VALID_OWNER = "pawarharsh05"
DIGEST = "a" * 64
VALID_IMAGE = (
    f"ghcr.io/{VALID_OWNER}/secure-supply-chain-pipeline/demo-app@sha256:{DIGEST}"
)


def run_script(*arguments: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["bash", str(SCRIPT), *arguments],
        check=False,
        capture_output=True,
        text=True,
    )


@pytest.mark.parametrize(
    "arguments",
    [[], [VALID_OWNER], [VALID_OWNER, VALID_IMAGE, "extra"]],
)
def test_script_requires_exactly_two_arguments(arguments):
    result = run_script(*arguments)
    assert result.returncode == 2
    assert "Usage:" in result.stderr


def test_script_rejects_invalid_owner_before_running_cosign():
    result = run_script("invalid_owner!", VALID_IMAGE)
    assert result.returncode == 2
    assert "Invalid GitHub owner" in result.stderr


def test_script_rejects_mutable_image_tags():
    mutable_image = (
        f"ghcr.io/{VALID_OWNER}/secure-supply-chain-pipeline/demo-app:latest"
    )
    result = run_script(VALID_OWNER, mutable_image)
    assert result.returncode == 2
    assert "immutable GHCR digest" in result.stderr


def test_script_rejects_an_image_from_an_unexpected_repository():
    wrong_image = (
        f"ghcr.io/{VALID_OWNER}/another-repository/demo-app@sha256:{DIGEST}"
    )
    result = run_script(VALID_OWNER, wrong_image)
    assert result.returncode == 2
    assert "immutable GHCR digest" in result.stderr


def test_script_rejects_malformed_digest_values():
    malformed_image = (
        f"ghcr.io/{VALID_OWNER}/secure-supply-chain-pipeline/demo-app@sha256:abcd"
    )
    result = run_script(VALID_OWNER, malformed_image)
    assert result.returncode == 2
    assert "immutable GHCR digest" in result.stderr


def test_script_normalizes_case_insensitive_owner_for_ghcr_and_cosign(tmp_path):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    captured = tmp_path / "cosign-args"
    cosign = bin_dir / "cosign"
    cosign.write_text(
        "#!/usr/bin/env bash\n"
        "printf '%s\\n' \"$*\" >> \"$COSIGN_CAPTURE\"\n",
        encoding="utf-8",
    )
    cosign.chmod(0o755)

    env = os.environ.copy()
    env["PATH"] = f"{bin_dir}:{env['PATH']}"
    env["COSIGN_CAPTURE"] = str(captured)
    image = (
        f"ghcr.io/{VALID_OWNER}/secure-supply-chain-pipeline/demo-app@sha256:{DIGEST}"
    )

    result = subprocess.run(
        ["bash", str(SCRIPT), VALID_OWNER.upper(), image],
        check=False,
        capture_output=True,
        text=True,
        env=env,
    )

    assert result.returncode == 0, result.stderr
    calls = captured.read_text(encoding="utf-8")
    assert (
        "https://github.com/pawarharsh05/secure-supply-chain-pipeline/"
        ".github/workflows/ci.yml@refs/heads/main"
    ) in calls
    assert image in calls
