resource "kind_cluster" "demo" {
  name            = "secure-demo"
  wait_for_ready  = true
  kubeconfig_path = local.kubeconfig_path
}