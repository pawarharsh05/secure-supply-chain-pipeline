# SBOM and Attestation Verification

The main-branch release workflow generates a CycloneDX JSON SBOM for the immutable image digest,
uploads it as a workflow artifact, and attaches a Cosign SBOM attestation to that digest.

## Download and inspect the SBOM

Open the successful workflow run in GitHub Actions and download its SBOM artifact. Alternatively,
use GitHub CLI to download the artifacts for a run:

```bash
gh run download <run-id> --dir ./artifacts
find ./artifacts -name '*.cdx.json' -o -name 'sbom*.json'
```

Inspect the CycloneDX document with a JSON-aware tool:

```bash
jq '.bomFormat, .specVersion, (.components | length)' ./artifacts/sbom.cdx.json
```

Review component names and versions, and compare unexpected or high-risk components with the
dependency and vulnerability scan results. An SBOM records inventory; it does not itself prove
that an image is safe.

## Verify the image signature

Set `IMAGE` to the exact digest printed by the release workflow:

```bash
IMAGE='ghcr.io/<owner>/secure-supply-chain-pipeline/demo-app@sha256:<digest>'

cosign verify \
  --certificate-identity 'https://github.com/<owner>/secure-supply-chain-pipeline/.github/workflows/ci.yml@refs/heads/main' \
  --certificate-oidc-issuer 'https://token.actions.githubusercontent.com' \
  "$IMAGE"
```

Replace `<owner>` with the repository owner and retain the `@sha256:` digest. Do not verify a
mutable tag when making a release decision.

## Verify the SBOM attestation

```bash
cosign verify-attestation \
  --type cyclonedx \
  --certificate-identity 'https://github.com/<owner>/secure-supply-chain-pipeline/.github/workflows/ci.yml@refs/heads/main' \
  --certificate-oidc-issuer 'https://token.actions.githubusercontent.com' \
  "$IMAGE"
```

A successful verification establishes that the attestation is cryptographically associated with
the expected image and trusted workflow identity. Review the decoded predicate separately to
confirm that its component inventory is appropriate for the release.
