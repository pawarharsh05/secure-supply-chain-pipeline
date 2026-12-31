#!/usr/bin/env bash
# Demonstrates the admission gate: a signed image runs, an unsigned image is rejected.
# Usage: scripts/demo.sh <github-owner> <signed-image-with-digest>
set -euo pipefail

if [[ $# -ne 2 ]]; then
  echo "Usage: $0 <github-owner> <signed-image-with-digest>" >&2
  exit 2
fi

OWNER="$1"
SIGNED_IMAGE="$2"
REPO="secure-supply-chain-pipeline"
if [[ ! "$OWNER" =~ ^[A-Za-z0-9]([A-Za-z0-9-]{0,37}[A-Za-z0-9])?$ ]]; then
  echo "Invalid GitHub owner: $OWNER" >&2
  exit 2
fi

OWNER_LC="${OWNER,,}"
EXPECTED_PREFIX="ghcr.io/${OWNER_LC}/${REPO}/demo-app@sha256:"
if [[ "$SIGNED_IMAGE" != "$EXPECTED_PREFIX"* || ! "$SIGNED_IMAGE" =~ @sha256:[a-fA-F0-9]{64}$ ]]; then
  echo "Signed image must be an immutable GHCR digest for ${OWNER_LC}/${REPO}/demo-app." >&2
  exit 2
fi

UNSIGNED_IMAGE="ghcr.io/${OWNER_LC}/${REPO}/demo-app:unsigned"

export KUBECONFIG="terraform/kubeconfig"

echo "=== Demo 1: signed image (expected: admitted) ==="
kubectl delete pod signed-demo --ignore-not-found
kubectl run signed-demo --image="${SIGNED_IMAGE}" --restart=Never
kubectl wait --for=condition=Ready pod/signed-demo --timeout=90s
kubectl get pod signed-demo

echo
echo "=== Demo 2: unsigned image (expected: rejected by Kyverno) ==="
# Requires: docker login ghcr.io (use a PAT with write:packages)
docker build -t "${UNSIGNED_IMAGE}" app
docker push "${UNSIGNED_IMAGE}"
# Remove a previous demo Pod so an "already exists" error cannot look like policy enforcement.
kubectl delete pod unsigned-demo --ignore-not-found

if output="$(kubectl run unsigned-demo --image="${UNSIGNED_IMAGE}" --restart=Never 2>&1)"; then
  echo "UNEXPECTED: unsigned image was admitted" >&2
  exit 1
elif grep -Eiq 'admission webhook "[^"]*kyverno[^"]*" denied the request|verify-signed-images' <<< "${output}"; then
  echo "OK: Kyverno rejected the unsigned image as expected"
else
  echo "ERROR: the unsigned Pod request failed, but a Kyverno policy rejection was not confirmed." >&2
  printf '%s\\n' "${output}" >&2
  exit 1
fi