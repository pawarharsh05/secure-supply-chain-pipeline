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

Review the plan before applying it. The Terraform configuration creates or manages GitHub
repository controls and the local kind/Kyverno environment. Enable branch protection only after
the `main` branch and required workflow checks exist:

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

## Cleanup

Destroy only the demo infrastructure when it is no longer needed:

```bash
cd terraform
terraform destroy
```

Review the destroy plan before confirming. Terraform state and repository configuration are
separate concerns; destroying the demo cluster does not remove the GitHub repository itself.
