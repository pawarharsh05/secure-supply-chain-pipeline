#!/usr/bin/env bash
# Verify the signature and CycloneDX SBOM attestation for a release image.
# Usage: bash scripts/verify-release.sh <github-owner> <image@sha256:digest>
set -euo pipefail

usage() {
  echo "Usage: $0 <github-owner> <image@sha256:digest>" >&2
  exit 2
}

[[ $# -eq 2 ]] || usage

OWNER="$1"
OWNER_LC="${OWNER,,}"
IMAGE="$2"
REPOSITORY="secure-supply-chain-pipeline"
OIDC_ISSUER="https://token.actions.githubusercontent.com"
IDENTITY="https://github.com/${OWNER_LC}/${REPOSITORY}/.github/workflows/ci.yml@refs/heads/main"

if [[ ! "$OWNER" =~ ^[A-Za-z0-9]([A-Za-z0-9-]{0,37}[A-Za-z0-9])?$ ]]; then
  echo "Invalid GitHub owner: $OWNER" >&2
  exit 2
fi

EXPECTED_PREFIX="ghcr.io/${OWNER_LC}/${REPOSITORY}/demo-app@sha256:"
if [[ "$IMAGE" != "$EXPECTED_PREFIX"* || ! "$IMAGE" =~ @sha256:[a-fA-F0-9]{64}$ ]]; then
  echo "Image must be an immutable GHCR digest for ${OWNER}/${REPOSITORY}/demo-app." >&2
  exit 2
fi

if ! command -v cosign >/dev/null 2>&1; then
  echo "cosign is required. Install it from https://docs.sigstore.dev/cosign/system_config/installation/." >&2
  exit 127
fi

echo "Verifying image signature..."
cosign verify \
  --certificate-identity "$IDENTITY" \
  --certificate-oidc-issuer "$OIDC_ISSUER" \
  "$IMAGE"

echo "Verifying CycloneDX SBOM attestation..."
cosign verify-attestation \
  --type cyclonedx \
  --certificate-identity "$IDENTITY" \
  --certificate-oidc-issuer "$OIDC_ISSUER" \
  "$IMAGE" >/dev/null

echo "Signature and CycloneDX attestation verified for $IMAGE"
