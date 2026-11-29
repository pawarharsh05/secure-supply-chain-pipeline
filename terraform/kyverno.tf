
resource "helm_release" "kyverno" {
  name             = "kyverno"
  repository       = "https://kyverno.github.io/kyverno"
  chart            = "kyverno"
  namespace        = "kyverno"
  create_namespace = true
  version          = var.kyverno_chart_version
  wait             = true
  timeout          = 600

  depends_on = [kind_cluster.demo]
}

resource "kubectl_manifest" "verify_signed_images" {
  depends_on = [helm_release.kyverno]

  yaml_body = yamlencode({
    apiVersion = "policies.kyverno.io/v1"
    kind       = "ImageValidatingPolicy"

    metadata = {
      name = "verify-signed-images"
    }

    spec = {
      validationActions = ["Deny"]
      failurePolicy     = "Fail"

      webhookConfiguration = {
        timeoutSeconds = 30
      }

      matchConstraints = {
        resourceRules = [{
          apiGroups   = [""]
          apiVersions = ["v1"]
          operations  = ["CREATE", "UPDATE"]
          resources   = ["pods"]
        }]
      }

      matchImageReferences = [{
        glob = "ghcr.io/${lower(var.github_owner)}/${var.repository_name}/*"
      }]

      attestors = [{
        name = "cosign"

        cosign = {
          keyless = {
            identities = [{
              issuer  = "https://token.actions.githubusercontent.com"
              subject = "https://github.com/${var.github_owner}/${var.repository_name}/.github/workflows/ci.yml@refs/heads/main"
            }]
          }

          ctlog = {
            url = "https://rekor.sigstore.dev"
          }
        }
      }]

      validationConfigurations = {
        mutateDigest = true
        verifyDigest = true
        required     = true
      }

      validations = [{
        expression = "images.containers.map(image, verifyImageSignatures(image, [attestors.cosign])).all(e, e > 0)"
        message    = "Image signature verification failed. Only trusted GitHub Actions signed images are allowed."
      }]
    }
  })
}