output "repository_url" {
  value = github_repository.pipeline.html_url
}

output "repository_clone_url" {
  value = github_repository.pipeline.http_clone_url
}

output "kubeconfig_path" {
  value = local.kubeconfig_path
}