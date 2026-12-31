# Troubleshooting Runbook

Use this guide to identify common failures in the local demonstration environment and the GitHub Actions release pipeline. Do not bypass a security control to make a failed check pass; identify and correct the underlying configuration or artifact.

## GitHub Actions

### Gitleaks reports a finding

Gitleaks scans the repository history, not only the latest working tree. If a real credential was committed, revoke or rotate it first. Removing the value in a later commit does not make the exposed credential safe. Follow the repository's security policy for incident handling before rewriting history.

### Semgrep or unit tests fail

Reproduce the checks from the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r app/requirements.txt pytest semgrep
semgrep scan --config auto --error app/
(cd app && pytest -q)
```

Review the first failing rule or test assertion. Keep a regression test with any application fix.

### Python dependency audit reports an advisory

Run the audit locally against the pinned application requirements:

```bash
pip-audit -r app/requirements.txt
```

Review the advisory identifier, affected version range, and available fixed version. Update the
pinned dependency to a patched compatible release, run the application tests, and rebuild the image.
Do not suppress an advisory simply to make the workflow pass; document any unavoidable exception
and its mitigation.

### Trivy reports a critical image vulnerability

Check the affected package and fixed version in the Trivy job output. Prefer upgrading the base image or the affected dependency to a patched release, then rebuild and rescan the image. Do not suppress a finding solely to obtain a green check; document any justified exception with its scope and expiry.

### Terraform / Checkov reports a finding

Run formatting and validation from the repository root:

```bash
bash scripts/check-terraform.sh
checkov -d terraform --quiet --compact
```

Checkov currently runs in soft-fail mode in CI. Treat its findings as issues to resolve even when the workflow reports success. Review the complete Terraform plan before applying infrastructure changes.

## GHCR publishing and image access

- Confirm the release job ran from the `main` branch and the preceding security job passed.
- Confirm the package exists under the expected GHCR owner and repository path.
- The local kind demo pulls the image anonymously; make the package public only when that is appropriate for the project.
- Use the immutable `sha256` digest printed by the release job rather than a mutable tag.

To inspect package visibility, open the package in GitHub and review its Package settings. Do not put a personal access token in source control or workflow output.

## Cosign signature and SBOM verification

First verify the signature against the expected workflow identity and OIDC issuer. Then verify the CycloneDX attestation. Use the exact digest from the release job:

```bash
bash scripts/verify-release.sh <github-owner> ghcr.io/<github-owner>/secure-supply-chain-pipeline/demo-app@sha256:<digest>
```

The helper requires an immutable digest and checks that the owner in the image reference matches the supplied owner. If verification fails, check that the image was published by this repository's `main` workflow and that the identity path and issuer match the workflow configuration. Do not trust an image merely because it exists in GHCR.

## Kyverno rejects a Pod

Check the following in order:

1. Confirm Kyverno's admission controller is ready: `kubectl -n kyverno get pods`.
2. Confirm the image is in the configured GHCR namespace and uses the expected repository path.
3. Confirm the image is referenced by digest and was signed by this repository's `main` workflow.
4. Verify the signature locally with the command above.
5. Inspect policy reports and Kyverno controller logs for identity, signature, or transparency-log errors.

The demonstration policy intentionally applies only to its configured image namespace. It is fail-closed for matching images; do not change the failure policy to `Ignore` to admit an unverified image.

## Application health checks

For a locally running container:

```bash
docker ps
docker logs <container-id>
docker inspect --format '{{.State.Health.Status}}' <container-id>
curl --fail --include http://127.0.0.1:8080/health
curl --fail --include http://127.0.0.1:8080/ready
curl --fail --include http://127.0.0.1:8080/version
```

- `/health` reports whether the process responds to HTTP.
- `/ready` is the readiness endpoint used before routing traffic.
- `/version` reports the build commit injected through `GIT_COMMIT`.

Each response includes a server-generated `X-Request-ID`. Include that value when reporting an issue so it can be correlated with available logs.

## Terraform cleanup and state

Terraform manages both local demonstration infrastructure and GitHub repository resources. Before applying or destroying anything, inspect the full plan and confirm the active workspace and state. A full `terraform destroy` can delete the GitHub repository and its settings as well as the local kind environment. Never treat it as a cluster-only cleanup command.


## Request correlation and log privacy

Every API response includes a server-generated `X-Request-ID`. Use this value to correlate a
client report with the corresponding structured request log. The application logs the URL path,
HTTP method, status code, request ID, and request duration; it deliberately does not log query
strings, which may contain credentials or other sensitive values. Do not add authorization
headers, cookies, tokens, or full query strings to application logs when extending the service.

## Admission demo input validation

The demo script validates both arguments before invoking Docker or kubectl. The owner must be a
valid GitHub username, and the signed image must use the expected GHCR repository path with a
64-character SHA-256 digest. Use the repository owner in the first argument and the exact immutable
digest printed by the release workflow in the second argument:

```bash
scripts/demo.sh <github-owner> ghcr.io/<github-owner>/secure-supply-chain-pipeline/demo-app@sha256:<digest>
```

GitHub owner names are case-insensitive; the helper normalizes the owner to lowercase when
constructing GHCR references. A mutable tag such as `:latest`, a digest from another repository,
or a malformed digest is rejected before any cluster operation.
