# Kubernetes Deployment Example

This manifest deploys the Flask demo API with Kubernetes health probes and a restricted container security context. It deliberately references an immutable image digest so the workload that is admitted is the artifact that was verified.

## 1. Select a signed release

After a successful push to `main`, copy the GHCR image digest printed by the release workflow. Replace both placeholders in `kubernetes/deployment.yaml`:

- `<github-owner>` with the lowercase GitHub owner.
- `<64-hex-digest>` with the digest value, without the `sha256:` prefix.

Do not replace the digest with a mutable tag. The Kyverno policy verifies the trusted workflow identity and signature for images in the configured GHCR namespace.

## 2. Apply and inspect the workload

```bash
kubectl apply -f kubernetes/deployment.yaml
kubectl apply -f kubernetes/service.yaml
kubectl rollout status deployment/secure-supply-chain-demo --timeout=120s
kubectl get pods -l app.kubernetes.io/name=secure-supply-chain-demo
kubectl describe deployment secure-supply-chain-demo
```

If the Pod is rejected, use the [troubleshooting runbook](troubleshooting.md) to inspect Kyverno and verify the image signature. Do not bypass the admission policy.

## 3. Reach the API locally

```bash
kubectl port-forward service/secure-supply-chain-demo 8080:80
```

In another terminal:

```bash
curl --fail http://127.0.0.1:8080/health
curl --fail http://127.0.0.1:8080/ready
curl --fail http://127.0.0.1:8080/version
```

## Security settings

The Pod does not receive an automatically mounted service-account token. The container runs as the non-root user baked into the image, uses the RuntimeDefault seccomp profile, drops Linux capabilities, disallows privilege escalation, and mounts a small writable `/tmp` volume while keeping the container root filesystem read-only.

The deployment includes CPU and memory requests/limits plus separate readiness and liveness probes. Tune resource values against observed workload behavior before using this as a production baseline.

## Remove the example

```bash
kubectl delete -f kubernetes/service.yaml
kubectl delete -f kubernetes/deployment.yaml
```
