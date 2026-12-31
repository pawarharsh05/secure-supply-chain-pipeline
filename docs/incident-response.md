# Security Incident Response

This runbook provides a practical first response for suspected credential exposure, compromised
release artifacts, or unexpected admission behavior in this educational project.

## 1. Triage and preserve evidence

- Identify the affected repository, branch, commit SHA, workflow run, image digest, and time window.
- Preserve relevant workflow logs and sanitized error output.
- Determine whether the event affects source code, CI credentials, GHCR packages, signing identity,
  Terraform state, or the Kubernetes cluster.
- Do not paste secrets, private keys, kubeconfigs, or unredacted logs into public issues.

## 2. Exposed credential

- Revoke the exposed token or credential at its issuing provider immediately.
- Rotate dependent credentials and review recent authentication and audit activity.
- Remove the secret from the current source tree, then assess Git history and build logs.
- Do not assume deleting a file or rewriting the latest commit invalidates a leaked credential.
- Prefer short-lived, least-privilege credentials and GitHub OIDC where supported.

## 3. Suspected compromised image or release

- Stop promoting or deploying the affected image digest.
- Record the exact digest and associated source commit.
- Verify the signature and provenance independently; do not trust a mutable tag.
- Review workflow changes, action references, permissions, and the signing workflow identity.
- Rebuild from a reviewed commit after the cause is understood. Do not overwrite evidence.

## 4. Admission policy concern

- Inspect the Kyverno policy and the exact admission event.
- Confirm whether the failure is a policy denial or a cluster/network/registry error.
- If trust configuration is suspect, pause deployment and review the allowed certificate identity
  and OIDC issuer before changing policy.
- Do not disable signature verification as a routine workaround.

## 5. Recovery and follow-up

- Document impact, timeline, root cause, containment, and recovery actions.
- Add a regression test or policy check for the failure mode.
- Review permissions and secret exposure paths.
- Share only sanitized findings through the appropriate private disclosure channel.

For vulnerabilities, follow [SECURITY.md](../SECURITY.md). This project is a demonstration and does
not provide a staffed incident-response service or guaranteed response time.
