# Secure Release Checklist

Use this checklist for a release from the protected `main` branch. It is a review aid, not a
substitute for inspecting the actual workflow run and artifacts.

## Before release

- [ ] Changes are reviewed and merged to the intended branch.
- [ ] Required CI jobs completed successfully; no startup failures or skipped security gates remain unexplained.
- [ ] Secret scanning, SAST, unit tests, dependency checks, and container scanning have been reviewed.
- [ ] The release workflow ran from the expected repository and branch.
- [ ] The published image is referenced by an immutable SHA-256 digest, not a mutable tag.

## Verify release artifacts

- [ ] Record the exact GHCR image digest from the workflow output.
- [ ] Verify the image signature with `scripts/verify-release.sh`.
- [ ] Verify the CycloneDX SBOM attestation for the same image digest.
- [ ] Confirm the certificate identity points to this repository's `ci.yml` workflow on `main`.
- [ ] Inspect the SBOM for unexpected packages and review critical vulnerabilities.

Example:

```bash
bash scripts/verify-release.sh <github-owner> ghcr.io/<github-owner>/secure-supply-chain-pipeline/demo-app@sha256:<digest>
```

## Admission validation

- [ ] Confirm the Kyverno policy trusts only the intended workflow identity.
- [ ] Confirm a signed digest is admitted in the target test cluster.
- [ ] Confirm an unsigned image is rejected specifically by the admission policy.
- [ ] Distinguish policy rejection from unrelated cluster, registry, or networking errors.
- [ ] Capture sanitized evidence and the workflow run URL.

## After release

- [ ] Record the release digest, commit SHA, workflow URL, and verification outcome.
- [ ] Review alerts and newly disclosed critical vulnerabilities.
- [ ] Revoke or rotate any credential suspected of exposure.
- [ ] Document exceptions with an owner, reason, and review date.

Never mark a check complete based only on a commit existing or a workflow being triggered. Use the
actual job conclusion and verification output.
