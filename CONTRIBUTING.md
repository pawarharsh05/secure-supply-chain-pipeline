# Contributing

Contributions should improve the security, reproducibility, or clarity of the supply-chain demo.
Keep changes focused and explain the threat or operational problem they address.

## Development setup

Requirements: Python 3.12, Docker, Terraform 1.6 or later, kubectl, and the Trivy CLI.
For the Kubernetes admission demo, Docker and a local kind cluster are also required.

Create an isolated Python environment and install the project and validation tools:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r app/requirements.txt pytest semgrep checkov pip-audit==2.10.1
```

## Before opening a pull request

Install the development tools listed above, then run the complete local preflight from the repository
root:

```bash
make all-checks
```

This runs shell syntax checks, Terraform formatting and validation, Checkov, the Python dependency
audit, Semgrep, and the application test suite. The tests also protect workflow permissions, full
SHA action pinning, main-only release permissions, release-script input validation, Kubernetes
pod hardening, and the Kyverno admission policy.

Build and scan the container image locally:

```bash
docker build --build-arg GIT_COMMIT="$(git rev-parse HEAD)" -t demo-app:local ./app
docker image inspect demo-app:local --format '{{json .Config.Healthcheck}}'
trivy image --severity CRITICAL --exit-code 1 --ignore-unfixed demo-app:local
```

## Pull request expectations

- Describe the problem, the change, and how it was validated.
- Add or update tests when application behavior changes.
- Keep GitHub Actions pinned to full commit SHAs.
- Keep workflow permissions least-privileged; do not add secrets to workflow logs.
- Do not commit Terraform state, local kubeconfig files, `.tfvars`, tokens, or generated artifacts.
- Update the threat model or operational documentation when a security control changes.
- Call out any check that could not be run and why.

A pull request should be small enough to review and should not weaken an existing security gate
without a documented reason.
