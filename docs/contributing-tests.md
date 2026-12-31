# Test Strategy

Tests should protect observable application behavior and security boundaries without requiring
production credentials, a live registry, or a running Kubernetes cluster.

## Flask tests

Application tests live under `app/test_*.py` and use Flask's test client. Prefer assertions on
HTTP status, JSON response shape, request IDs, and structured log fields. Avoid adding permanent
routes to the module-level Flask application from a test; use fixtures or monkeypatch an existing
view and ensure state is restored after the test.

## Script contract tests

Shell helper tests should invoke scripts with controlled arguments and assert:

- Invalid argument counts return a usage error.
- Invalid owners, image repositories, tags, or digests fail before external tools run.
- External commands can be replaced with temporary test doubles when their arguments need checking.
- Failure output is actionable and does not reveal credentials.

Keep test doubles isolated in a temporary directory and pass environment variables explicitly.

## Workflow and infrastructure contracts

The suite includes static contract checks for workflow permissions, pinned actions, Terraform
configuration, Kubernetes hardening, and admission policy. These checks are useful guardrails but
are not a substitute for running the real tools or applying infrastructure in a disposable
environment.

## Run tests

```bash
make test
make shell-check
make all-checks
```

Run the relevant focused test while iterating, then run the broader suite before opening a pull
request. Record failures accurately; a workflow startup failure is not a passing test result.
