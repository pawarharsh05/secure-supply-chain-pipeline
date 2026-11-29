#!/usr/bin/env bash
# Demonstrates the admission gate: a signed image runs, an unsigned image is rejected.
# Usage: scripts/demo.sh <github-owner> <signed-image-with-digest>
set -euo pipefail

OWNER="${1:?usage: demo.sh <github-owner> <signed-image-with-digest>}"
SIGNED_IMAGE="${2:?usage: demo.sh <github-owner> <signed-image-with-digest>}"
REPO="secure-supply-chain-pipeline"
OWNER_LC="$(echo "${OWNER}" | tr '[:upper:]' '[:lower:]')"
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
if kubectl run unsigned-demo --image="${UNSIGNED_IMAGE}" --restart=Never; then
  echo "UNEXPECTED: unsigned image was admitted" >&2
  exit 1
else
  echo "OK: unsigned image was rejected as expected"
fi