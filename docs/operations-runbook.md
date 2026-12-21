# Operations Runbook

This runbook covers the lifecycle of the local kind-based demonstration environment and the
container release produced by the GitHub Actions workflow.

## Prerequisites and configuration

Install Terraform 1.6 or later, Docker, kubectl, Git, and the Trivy CLI. Configure a GitHub token
through the `GITHUB_TOKEN` environment variable; never place it in a committed file.

From the repository root:

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
# Set github_owner in terraform.tfvars.
terraform init
terraform plan
terraform apply
```

Review the plan before applying it. The Terraform configuration manages GitHub repository controls
and the local kind/Kyverno environment. Enable branch protection only after the `main` branch and
required workflow checks exist:

```bash
terraform apply -var enable_branch_protection=true
```

The project uses Terraform's local state unless a backend is configured. Keep state and
`terraform.tfvars` private and backed up; do not commit them. For shared or production use, move
state to an access-controlled remote backend with locking.

## Release flow

A push to `main` runs the security pipeline. After the configured gates pass, the workflow:

1. Builds and pushes a multi-architecture image to GHCR.
2. Generates a CycloneDX SBOM for the pushed image digest.
3. Signs that immutable digest with Cosign keyless signing.
4. Attests the SBOM to the same digest.

Use the digest printed by the workflow, not a mutable tag, for deployment and verification. The
kind demo pulls the package anonymously, so the README's GHCR package-visibility step must be
completed when the package is private.

A manual workflow run on `main` also reaches the release steps; manual runs on other branches do
not publish or sign an image.

## Admission demonstration

After obtaining the signed image reference from a successful main-branch run:

```bash
docker login ghcr.io
scripts/demo.sh <github-owner> <signed-image-reference-with-digest>
```

The signed image should be admitted by Kyverno. The script then attempts to deploy an unsigned
image in the same GHCR namespace; the policy should reject it.

## Cleanup warning

The Terraform configuration manages both local demonstration infrastructure and GitHub repository
resources. A full `terraform destroy` removes every resource tracked in the active workspace; this
can include the GitHub repository and its settings, not just the kind cluster.

Before any destroy operation, inspect the complete plan and confirm exactly which resources are in
state. Do not use a full destroy merely to remove the local cluster when the repository is still
managed by that state. Keep a secure backup of state before making lifecycle changes.
