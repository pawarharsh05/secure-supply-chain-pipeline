# Secure Supply Chain Pipeline

A DevSecOps reference project: every commit is scanned, every release image gets an SBOM and a
keyless signature, and the Kubernetes cluster only admits images signed by this repository's own workflow.
All infrastructure and repository security settings are defined as code with Terraform.

## Architecture

```mermaid
flowchart LR
    A[Commit / PR] --> B[Gitleaks<br/>secrets]
    B --> C[Semgrep<br/>SAST]
    C --> D[Unit tests]
    D --> E[Docker build]
    E --> F[Trivy<br/>fail on CRITICAL]
    F --> G[Push to GHCR<br/>main only]
    G --> H[Syft SBOM]
    H --> I[Cosign keyless sign<br/>+ SBOM attestation]
    I --> J[(Sigstore<br/>Fulcio + Rekor)]
    I --> K[Kyverno admission<br/>kind cluster]
    K -->|signed| L[Pod runs]
    K -->|unsigned| M[Rejected]
```

## What is in the repository

| Path | Purpose |
|------|---------|
| `app/` | Small Flask service, non-root Dockerfile, unit tests |
| `.github/workflows/ci.yml` | Security gates, build, SBOM, signing |
| `terraform/` | GitHub repo hardening, kind cluster, Kyverno, signed-image policy |
| `scripts/` | Action pinning and the admission demo |
| `docs/threat-model.md` | Threats, controls and lessons learned |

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
cd terraform && terraform apply -var enable_branch_protection=true && cd ..

# 5. Run the admission demo (use the signed image reference printed by the workflow)
docker login ghcr.io
scripts/demo.sh <your-username> ghcr.io/<your-username>/secure-supply-chain-pipeline/demo-app@sha256:<digest>
```

## Hardening notes

- Run `scripts/pin-actions.sh` before the first push so every action is pinned to a commit SHA.
- Verify that the Trivy action release you use is a patched release (see `docs/threat-model.md`).
- Verify a signature manually:

```bash
cosign verify \
  --certificate-identity "https://github.com/<owner>/secure-supply-chain-pipeline/.github/workflows/ci.yml@refs/heads/main" \
  --certificate-oidc-issuer "https://token.actions.githubusercontent.com" \
  ghcr.io/<owner>/secure-supply-chain-pipeline/demo-app@sha256:<digest>
```

## Cleanup

```bash
cd terraform && terraform destroy
```