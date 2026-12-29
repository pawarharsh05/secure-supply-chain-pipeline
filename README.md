# Secure Supply Chain Pipeline

A DevSecOps reference project: every commit is scanned, every release image gets build provenance,
an SBOM, and a keyless signature, and the Kubernetes cluster only admits images signed by this
repository's own workflow. All infrastructure and repository security settings are defined as code
with Terraform.

## Architecture

```mermaid
flowchart LR
    A[Commit / PR] --> B[Gitleaks<br/>secrets]
    B --> C[Semgrep<br/>SAST]
    C --> D[Unit tests]
    D --> E[Docker build]
    E --> F[Trivy<br/>fail on CRITICAL]
    F --> G[Main-only release job]
    G --> H[GHCR multi-arch image + provenance]
    H --> I[Syft SBOM + Cosign keyless signature]
    I --> J[(Sigstore<br/>Fulcio + Rekor)]
    I --> K[Kyverno admission]
    K -->|signed| L[Pod runs]
    K -->|unsigned| M[Rejected]
```

## What is in the repository

| Path | Purpose |
|------|---------|
| `app/` | Small Flask service, non-root Dockerfile, health checks, and unit tests |
| `.github/workflows/ci.yml` | Secret scanning, SAST, tests, image scanning, build provenance, SBOM, signing |
| `terraform/` | GitHub repo hardening, kind cluster, Kyverno, signed-image policy |
| `scripts/` | Action pinning and the admission demo |
| `docs/threat-model.md` | Threats, controls and known limitations |

The demo API exposes `GET /health` for liveness, `GET /ready` for readiness, and `GET /version`
for the build commit. Every response carries a server-generated `X-Request-ID` for request
correlation. The image build injects the Git commit SHA through `GIT_COMMIT`; local runs without
build metadata return `unknown`.

## Security and project documentation

- [Security policy](SECURITY.md) — private vulnerability reporting and credential handling.
- [Contributing guide](CONTRIBUTING.md) — local checks and pull-request expectations.
- [Operations runbook](docs/operations-runbook.md) — Terraform lifecycle, release, admission demo, and cleanup.
- [Troubleshooting runbook](docs/troubleshooting.md) — CI failures, GHCR publishing, Cosign, Kyverno, and application health checks.
- [SBOM verification](docs/sbom-verification.md) — inspect the CycloneDX inventory and verify the attestation.
- [Admission policy](docs/admission-policy.md) — trusted workflow identity and Kyverno behavior.
- [Kubernetes deployment](docs/kubernetes-deployment.md) — deploy the signed image with health probes and restricted container settings.
- [Threat model](docs/threat-model.md) — threats, controls, and known limitations.

## Prerequisites

Terraform >= 1.6, Docker, kubectl, git, and a GitHub personal access token with the `repo` scope.
Optional: [pinact](https://github.com/suzuki-shunsuke/pinact) for SHA pinning.

## Quick start

```bash
# 1. Create the repository, kind cluster, Kyverno and the signed-image policy
export GITHUB_TOKEN=<your-token>
cd terraform
cp terraform.tfvars.example terraform.tfvars   # set github_owner
terraform init
terraform validate
terraform apply
cd ..

# 2. Push this project to the new repository
git init -b main
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/<your-username>/secure-supply-chain-pipeline.git
git push -u origin main

# 3. Wait for the workflow, then make the package public
#    GitHub -> Your profile -> Packages -> demo-app -> Package settings -> Change visibility -> Public
#    (the kind cluster pulls the image anonymously)

# 4. Enable branch protection
terraform -chdir=terraform apply -var enable_branch_protection=true

# 5. Run the admission demo (use the signed image reference printed by the workflow)
docker login ghcr.io
scripts/demo.sh <your-username> ghcr.io/<your-username>/secure-supply-chain-pipeline/demo-app@sha256:<digest>
```

## Hardening notes

- Run `scripts/pin-actions.sh` before the first push so every action is pinned to a commit SHA.
- Verify that the Trivy action release you use is a patched release (see `docs/threat-model.md`).
- Pull-request validation runs with read-only repository permissions. Only the separate main-branch release job can push packages or request an OIDC signing identity.
- Verify a signature manually:

```bash
cosign verify \
  --certificate-identity "https://github.com/<owner>/secure-supply-chain-pipeline/.github/workflows/ci.yml@refs/heads/main" \
  --certificate-oidc-issuer "https://token.actions.githubusercontent.com" \
  ghcr.io/<owner>/secure-supply-chain-pipeline/demo-app@sha256:<digest>
```

## Run CI checks locally

Run these checks from the repository root. Docker and the Trivy CLI must already be installed;
the Python tools can be installed in an isolated virtual environment.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r app/requirements.txt pytest semgrep checkov

# Unit tests
(cd app && pytest -q)

# Static application analysis and infrastructure-as-code scan
semgrep scan --config auto --error app/
checkov -d terraform --quiet --compact --soft-fail

# Build and scan the container image locally
docker build \
  --build-arg GIT_COMMIT="$(git rev-parse HEAD)" \
  -t demo-app:local ./app
trivy image --severity CRITICAL --exit-code 1 --ignore-unfixed demo-app:local
```

The Checkov command uses `--soft-fail` to match the current workflow: findings are reported but do
not fail that job. Remove the flag when you want local findings to return a failing exit code.

The `make all-checks` target runs the same non-registry preflight, including the Python dependency
audit. The application test suite also checks critical workflow permissions, action SHA pinning,
release verification inputs, Kubernetes pod hardening, and the Kyverno admission policy.

The GitHub Actions workflow also runs Gitleaks against the full Git history. On pushes to `main`,
it publishes the image to GHCR, generates a CycloneDX SBOM, and signs and attests the immutable
image digest with Cosign. Those release steps are intentionally not part of the local preflight.

## Cleanup warning

The Terraform configuration can manage the GitHub repository as well as the local kind/Kyverno
environment. A full `terraform destroy` removes all resources tracked by the active workspace and
may delete the GitHub repository and its settings. Review the complete destroy plan before
confirming; do not treat it as a cluster-only cleanup command. See [the operations runbook](docs/operations-runbook.md).
