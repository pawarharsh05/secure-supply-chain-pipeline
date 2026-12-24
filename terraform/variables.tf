variable "github_owner" {
  type        = string
  description = "Your GitHub username (exact case)"

  validation {
    condition     = can(regex("^[A-Za-z0-9]([A-Za-z0-9-]{0,37}[A-Za-z0-9])?$", var.github_owner))
    error_message = "github_owner must be a valid GitHub username or organization name."
  }
}

variable "repository_name" {
  type        = string
  description = "Name of the GitHub repository to manage"
  default     = "secure-supply-chain-pipeline"

  validation {
    condition     = trimspace(var.repository_name) == var.repository_name && can(regex("^[A-Za-z0-9._-]{1,100}$", var.repository_name))
    error_message = "repository_name must be 1-100 characters and contain only letters, numbers, dots, underscores, or hyphens."
  }
}

variable "enable_branch_protection" {
  type        = bool
  description = "Enable branch protection on main. Set to true only after the first push."
  default     = false
}

variable "kyverno_chart_version" {
  type        = string
  description = "Kyverno Helm chart version. Pin it for reproducible builds (see: helm search repo kyverno/kyverno)."
  default     = null

  validation {
    condition     = var.kyverno_chart_version == null || can(regex("^[0-9]+\\.[0-9]+\\.[0-9]+$", var.kyverno_chart_version))
    error_message = "kyverno_chart_version must be a semantic version such as 3.2.0, or null."
  }
}
