resource "github_repository" "pipeline" {
  name        = var.repository_name
  description = "DevSecOps pipeline: scan, SBOM, keyless signing and admission control"
  visibility  = "public"

  # The first push comes from your local project, so no initial commit here.
  auto_init              = false
  delete_branch_on_merge = true

  security_and_analysis {
    secret_scanning {
      status = "enabled"
    }
    secret_scanning_push_protection {
      status = "enabled"
    }
  }
}

# Allow only the Docker actions used by the release workflow and the security tooling.
# Full SHA pinning remains mandatory for every action reference.
resource "github_actions_repository_permissions" "this" {
  repository           = github_repository.pipeline.name
  allowed_actions      = "selected"
  sha_pinning_required = true

  allowed_actions_config {
    github_owned_allowed = true
    patterns_allowed = [
      "docker/build-push-action@*",
      "docker/login-action@*",
      "docker/setup-buildx-action@*",
      "docker/setup-qemu-action@*",
      "sigstore/cosign-installer@*",
      "anchore/sbom-action@*",
      "gitleaks/gitleaks-action@*",
      "aquasecurity/trivy-action@*",
      "aquasecurity/setup-trivy@*",
    ]
  }
}

# Enable after the first push (needs the main branch to exist).
resource "github_branch_protection" "main" {
  count = var.enable_branch_protection ? 1 : 0

  repository_id = github_repository.pipeline.node_id
  pattern       = "main"

  required_status_checks {
    strict   = true
    contexts = ["security-and-build", "terraform-scan"]
  }

  required_pull_request_reviews {
    required_approving_review_count = 0 # solo project: no approvals needed, PR still required
  }

  enforce_admins = false
}

resource "github_repository_vulnerability_alerts" "this" {
  repository = github_repository.pipeline.name
  enabled    = true
}
