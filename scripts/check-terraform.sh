#!/usr/bin/env bash
# Run Terraform formatting, provider initialization, and configuration validation.
# Usage: bash scripts/check-terraform.sh
set -euo pipefail

if ! command -v terraform >/dev/null 2>&1; then
  echo "Terraform >= 1.6 is required. Install it before running this check." >&2
  exit 127
fi

echo "Checking Terraform formatting..."
terraform -chdir=terraform fmt -check -recursive

echo "Initializing providers without configuring a remote backend..."
terraform -chdir=terraform init -backend=false -input=false -lockfile=readonly

echo "Validating Terraform configuration..."
terraform -chdir=terraform validate

echo "Terraform formatting and validation passed."
