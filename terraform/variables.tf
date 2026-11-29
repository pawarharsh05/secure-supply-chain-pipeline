variable "github_owner" {
  type        = string
  description = "Your GitHub username (exact case)"
}

variable "repository_name" {
  type        = string
  description = "Name of the GitHub repository to manage"
  default     = "secure-supply-chain-pipeline"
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
}