# Secret Handling

## Local development

- Keep tokens and local environment variables outside tracked files.
- Never commit `.env`, Terraform state, kubeconfig files, private keys, or cloud credential files.
- Use a local secret manager or environment injection rather than hard-coding values in scripts.
- Avoid printing complete environments or command lines that may contain credentials.

## GitHub Actions

- Grant each job only the permissions it needs.
- Use GitHub OIDC for short-lived cloud or signing identity where supported.
- Restrict package-publishing and signing permissions to the release job on the trusted branch.
- Do not expose repository secrets to untrusted pull-request code.
- Pin third-party actions to reviewed full commit SHAs and update them deliberately.

## If a secret is committed

1. Revoke or rotate it immediately.
2. Check provider audit logs for unauthorized use.
3. Remove it from the current tree and assess exposure in Git history, workflow logs, and artifacts.
4. Notify maintainers through a private channel if the exposure affects the project.
5. Add a regression check to prevent recurrence.

Deleting a secret from a later commit does not invalidate the exposed credential and does not erase
the earlier value from Git history. Treat it as compromised until revoked.
