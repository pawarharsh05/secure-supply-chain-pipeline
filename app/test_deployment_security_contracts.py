"""Static security-contract tests for the Kubernetes and Kyverno examples."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEPLOYMENT = (ROOT / 'kubernetes' / 'deployment.yaml').read_text(encoding='utf-8')
KYVERNO = (ROOT / 'terraform' / 'kyverno.tf').read_text(encoding='utf-8')


def test_pod_does_not_receive_an_automatically_mounted_service_account_token():
    assert 'automountServiceAccountToken: false' in DEPLOYMENT


def test_pod_uses_non_root_identity_and_runtime_default_seccomp():
    assert 'runAsNonRoot: true' in DEPLOYMENT
    assert 'type: RuntimeDefault' in DEPLOYMENT


def test_container_drops_capabilities_and_blocks_privilege_escalation():
    assert 'allowPrivilegeEscalation: false' in DEPLOYMENT
    assert 'readOnlyRootFilesystem: true' in DEPLOYMENT
    assert re.search(r'capabilities:\s*\n\s+drop:\s*\n\s+- ALL', DEPLOYMENT)


def test_workload_defines_resource_requests_and_limits():
    assert re.search(r'resources:\s*\n\s+requests:', DEPLOYMENT)
    assert re.search(r'resources:[\s\S]*?limits:', DEPLOYMENT)


def test_image_reference_uses_a_digest_placeholder_not_a_mutable_tag():
    image_lines = [line.strip() for line in DEPLOYMENT.splitlines() if 'image:' in line]
    assert len(image_lines) == 1
    assert '@sha256:<64-hex-digest>' in image_lines[0]
    assert ':latest' not in image_lines[0]


def test_kyverno_policy_fails_closed_and_denies_unverified_images():
    assert 'validationActions = ["Deny"]' in KYVERNO
    assert 'failurePolicy     = "Fail"' in KYVERNO
    assert 'mutateDigest = true' in KYVERNO
    assert 'verifyDigest = true' in KYVERNO
    assert 'required     = true' in KYVERNO


def test_kyverno_trusts_only_the_main_branch_workflow_identity():
    assert 'https://token.actions.githubusercontent.com' in KYVERNO
    assert '.github/workflows/ci.yml@refs/heads/main' in KYVERNO