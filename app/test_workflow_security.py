"""Regression tests for the repository GitHub Actions security boundaries."""

import re
from pathlib import Path

WORKFLOW_PATH = Path(__file__).resolve().parents[1] / '.github' / 'workflows' / 'ci.yml'
WORKFLOW = WORKFLOW_PATH.read_text(encoding='utf-8')


def _job_section(name: str) -> str:
    lines = WORKFLOW.splitlines()
    start = next(
        (index for index, line in enumerate(lines) if line == f'  {name}:'),
        None,
    )
    assert start is not None, f'Missing workflow job: {name}'
    end = next(
        (
            index
            for index in range(start + 1, len(lines))
            if re.match(r'^  [A-Za-z0-9_-]+:$', lines[index])
        ),
        len(lines),
    )
    return '\n'.join(lines[start:end])


def test_workflow_denies_all_permissions_by_default():
    assert re.search(r'(?m)^permissions:\s*\{\}\s*$', WORKFLOW)


def test_every_github_action_is_pinned_to_a_full_commit_sha():
    references = re.findall(r'(?m)^\s*uses:\s*([^\s#]+)', WORKFLOW)
    assert references, 'Expected at least one GitHub Action reference'
    invalid = [
        reference
        for reference in references
        if not re.fullmatch(r'.+@[0-9a-f]{40}', reference)
    ]
    assert not invalid, f'Actions must use full commit SHAs: {invalid}'


def test_untrusted_pull_requests_do_not_use_pull_request_target():
    assert 'pull_request_target:' not in WORKFLOW


def test_pull_request_validation_has_read_only_repository_permissions():
    job = _job_section('security-and-build')
    assert re.search(r'(?m)^    permissions:\s*$', job)
    assert re.search(r'(?m)^      contents:\s*read\s*$', job)
    assert 'packages: write' not in job
    assert 'id-token: write' not in job


def test_release_job_is_main_only_and_waits_for_security_checks():
    job = _job_section('release')
    assert "if: github.ref == 'refs/heads/main'" in job
    assert 'needs: [security-and-build]' in job


def test_only_release_job_receives_publish_and_oidc_permissions():
    release = _job_section('release')
    assert re.search(r'(?m)^      contents:\s*read\s*$', release)
    assert re.search(r'(?m)^      packages:\s*write\s*$', release)
    assert re.search(r'(?m)^      id-token:\s*write\s*$', release)