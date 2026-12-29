.PHONY: help test semgrep checkov dependency-audit terraform-check shell-check docker-build trivy-scan verify-release all-checks

PYTHON ?= python3
IMAGE ?= demo-app:local
GIT_COMMIT ?= $(shell git rev-parse HEAD 2>/dev/null || printf 'unknown')

help:
	@printf '%s\n' \
	  'test             Run the Flask unit tests' \
	  'semgrep          Run the application static analysis scan' \
	  'checkov          Scan Terraform with the same soft-fail mode as CI' \
	  'dependency-audit Run pip-audit against pinned Python dependencies' \
	  'terraform-check  Run Terraform fmt, init, and validate checks' \
	  'shell-check      Check the syntax of repository shell scripts' \
	  'docker-build     Build the local demo image' \
	  'trivy-scan       Build the local image and scan for CRITICAL CVEs' \
	  'verify-release   Verify GITHUB_OWNER and IMAGE_DIGEST with Cosign' \
	  'all-checks       Run the local checks that do not require a registry'

test:
	cd app && $(PYTHON) -m pytest -q

semgrep:
	semgrep scan --config auto --error app/

checkov:
	checkov -d terraform --quiet --compact --soft-fail

dependency-audit:
	command -v pip-audit >/dev/null 2>&1 || (echo "Install pip-audit==2.10.1 first" >&2; exit 127)
	pip-audit -r app/requirements.txt

terraform-check:
	bash scripts/check-terraform.sh

shell-check:
	bash -n scripts/*.sh

docker-build:
	docker build --build-arg GIT_COMMIT="$(GIT_COMMIT)" --tag "$(IMAGE)" ./app

trivy-scan: docker-build
	trivy image --severity CRITICAL --exit-code 1 --ignore-unfixed "$(IMAGE)"

verify-release:
	test -n "$(GITHUB_OWNER)" || (echo "Set GITHUB_OWNER" >&2; exit 2)
	test -n "$(IMAGE_DIGEST)" || (echo "Set IMAGE_DIGEST to the full GHCR digest" >&2; exit 2)
	bash scripts/verify-release.sh "$(GITHUB_OWNER)" "$(IMAGE_DIGEST)"

all-checks: shell-check terraform-check checkov dependency-audit semgrep test
