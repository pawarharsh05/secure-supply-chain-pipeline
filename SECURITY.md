# Security Policy

## Scope

This repository is an educational DevSecOps reference project. It demonstrates CI security gates,
SBOM generation, keyless image signing, and Kubernetes admission verification. It is not a
production security certification or a guarantee that every dependency or configuration is secure.

## Reporting a vulnerability

Please do not publish credentials, exploit details, or an unpatched vulnerability in a public issue.

Use GitHub's **Report a vulnerability** option in the repository's Security tab when private
vulnerability reporting is available. Include the affected path or component, impact, reproduction
steps, and any suggested mitigation. If private reporting is unavailable, contact the repository
maintainer through the GitHub profile and request a private disclosure channel.

## Credentials and sensitive data

- Never commit personal access tokens, cloud credentials, private keys, kubeconfigs, or real
  production data.
- Revoke and rotate any credential that may have been exposed; removing it from the latest commit
  does not remove it from Git history.
- Keep Terraform state, local variable files, SBOMs containing sensitive metadata, and local
  environment files out of public commits.
- Use short-lived, least-privilege credentials for local and CI workflows.

## Supported versions

Only the current default branch is actively maintained as a demonstration. Please include the
commit SHA and workflow run URL when reporting a pipeline or admission-policy issue.
