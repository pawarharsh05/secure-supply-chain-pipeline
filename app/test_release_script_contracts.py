"""Tests for fail-fast validation in the release verification script."""

import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'verify-release.sh'
VALID_OWNER = 'pawarharsh05'
DIGEST = 'a' * 64
VALID_IMAGE = (
    f'ghcr.io/{VALID_OWNER}/secure-supply-chain-pipeline/demo-app@sha256:{DIGEST}'
)


def run_script(*arguments: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ['bash', str(SCRIPT), *arguments],
        check=False,
        capture_output=True,
        text=True,
    )


@pytest.mark.parametrize('arguments', [(), (VALID_OWNER,), (VALID_OWNER, VALID_IMAGE, 'extra')])
def test_script_requires_exactly_two_arguments(arguments):
    result = run_script(*arguments)
    assert result.returncode == 2
    assert 'Usage:' in result.stderr


def test_script_rejects_invalid_owner_before_running_cosign():
    result = run_script('invalid_owner!', VALID_IMAGE)
    assert result.returncode == 2
    assert 'Invalid GitHub owner' in result.stderr


def test_script_rejects_mutable_image_tags():
    mutable_image = f'ghcr.io/{VALID_OWNER}/secure-supply-chain-pipeline/demo-app:latest'
    result = run_script(VALID_OWNER, mutable_image)
    assert result.returncode == 2
    assert 'immutable GHCR digest' in result.stderr


def test_script_rejects_an_image_from_an_unexpected_repository():
    wrong_image = f'ghcr.io/{VALID_OWNER}/another-repository/demo-app@sha256:{DIGEST}'
    result = run_script(VALID_OWNER, wrong_image)
    assert result.returncode == 2
    assert 'immutable GHCR digest' in result.stderr


def test_script_rejects_malformed_digest_values():
    malformed_image = (
        f'ghcr.io/{VALID_OWNER}/secure-supply-chain-pipeline/demo-app@sha256:abcd'
    )
    result = run_script(VALID_OWNER, malformed_image)
    assert result.returncode == 2
    assert 'immutable GHCR digest' in result.stderr