# Threat Model

| # | Threat | Control | Tool |
|---|--------|---------|------|
| 1 | Compromised or re-tagged third-party action (tag poisoning) | Pin actions to full commit SHAs, restrict allowed actions, delayed dependency updates | pinact, Terraform `github_actions_repository_permissions`, Dependabot |
| 2 | Leaked secret in code or history | Pre-merge scan and push protection | Gitleaks, GitHub secret scanning |
| 3 | Insecure code patterns | Static analysis, build fails on findings | Semgrep |
| 4 | Vulnerable dependency or base image | Image scan, build fails on CRITICAL | Trivy |
| 5 | Unknown image contents | SBOM generated and attested per image | Syft (anchore/sbom-action), Cosign attest |
| 6 | Tampered or unofficial image reaches the cluster | Keyless signing in CI, signature verified at admission | Cosign, Sigstore, Kyverno |
| 7 | Over-privileged CI token | `permissions: {}` by default, least privilege per job | GitHub Actions |
| 8 | Insecure infrastructure code | IaC scanning in CI | Checkov |
| 9 | Direct pushes to main | Branch protection with required status checks | Terraform `github_branch_protection` |

## Lessons from the March 2026 Trivy incident

In March 2026 the Trivy scanner and its GitHub Action were compromised in a supply chain attack,
including re-pointed version tags. Consequences for this project:

- Security tools are part of the attack surface too, so every action is pinned to a commit SHA.
- Workflows use least-privilege tokens, so a compromised step cannot reach more than it needs.
- Signing happens on the image digest, and the cluster verifies the signer identity, not just a signature.
- No single control is enough; the pipeline layers several independent controls (defense in depth).

## Known limitations

- The demo cluster is local (kind), not a production cluster.
- Keyless signing relies on the public Sigstore infrastructure (Fulcio, Rekor).
- Trivy only reports known CVEs; zero-days are not detected.