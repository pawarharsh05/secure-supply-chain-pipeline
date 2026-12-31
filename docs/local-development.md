# Local Development

This guide covers the Flask service and repository checks without publishing an image or changing
a Kubernetes cluster.

## Prerequisites

- Python 3.12
- Git
- Docker, if building the container
- Terraform, if validating infrastructure

## Create an isolated Python environment

From the repository root:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r app/requirements.txt pytest
```

## Run the application tests

```bash
cd app
python -m pytest -q
cd ..
```

## Run repository checks

Install the optional tools used by the Makefile (Semgrep, Checkov, pip-audit, Terraform, and Docker)
before invoking the corresponding targets:

```bash
make shell-check
make test
make semgrep
make dependency-audit
make terraform-check
make all-checks
```

Some checks need external tools or network access. A missing executable is an environment issue;
install the documented tool rather than silently skipping the check.

## Run the service locally

```bash
cd app
python -m pip install gunicorn
GIT_COMMIT="$(git -C .. rev-parse HEAD)" gunicorn --bind 127.0.0.1:8080 app:app
```

In another terminal, inspect the health endpoints:

```bash
curl -i http://127.0.0.1:8080/health
curl -i http://127.0.0.1:8080/ready
curl -i http://127.0.0.1:8080/version
```

Stop the local process with Ctrl-C. Do not expose the development server to an untrusted network.

## Build the container locally

```bash
docker build --build-arg GIT_COMMIT="$(git rev-parse HEAD)" -t demo-app:local ./app
docker run --rm -p 8080:8080 demo-app:local
```

The container runs as an unprivileged user. Do not add credentials or local configuration to the
Docker build context; review the root `.dockerignore` before adding new files.
