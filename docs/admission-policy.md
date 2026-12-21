# Signed-Image Admission Policy

Terraform installs Kyverno into the local kind cluster and applies an
`ImageValidatingPolicy` named `verify-signed-images`.

## What the policy enforces

The policy applies to Pod create and update operations for images matching:

```text
ghcr.io/<lowercase-owner>/<repository-name>/*
```

For matching images, it requires a valid Cosign keyless signature from the identity of this
repository's `main` branch workflow:

- OIDC issuer: `https://token.actions.githubusercontent.com`
- Certificate identity:
  `https://github.com/<owner>/<repository-name>/.github/workflows/ci.yml@refs/heads/main`
- Transparency log: `https://rekor.sigstore.dev`

The policy uses deny validation and a fail-closed failure policy. It requires digest verification,
mutates image references to digests, and validates signatures before the Pod is admitted.

## Expected behavior

| Scenario | Expected result |
|---|---|
| Image signed by this repository's trusted main workflow | Admitted, provided the image and signature are otherwise valid |
| Unsigned image in the matching GHCR namespace | Denied |
| Image signed by a different workflow identity | Denied |
| Signature or transparency-log verification cannot be completed | Denied under the fail-closed policy |
| Image outside the policy's matching namespace | Not evaluated by this policy |

The final row is important: this demonstration policy is scoped to one image namespace. It is not a
cluster-wide policy for every possible registry.

## Test the control

Use the signed digest produced by a successful main-branch workflow:

```bash
scripts/demo.sh <github-owner> <signed-image-reference-with-digest>
```

The script first deploys the signed image and then attempts to deploy an unsigned image in the
same namespace. Confirm the unsigned Pod is rejected by the admission webhook.

## Troubleshooting

- Check that Kyverno is ready before applying workloads.
- Confirm the image reference uses the expected lowercase GHCR owner and repository path.
- Confirm the certificate identity points to `ci.yml@refs/heads/main`, not a feature branch.
- Verify the image by digest with `cosign verify` before troubleshooting the cluster policy.
- Check Kyverno policy reports and controller logs for signature, identity, or Rekor errors.

Do not weaken the failure policy to `Ignore` to make an unsigned image pass; fix the signing or
identity configuration instead.
