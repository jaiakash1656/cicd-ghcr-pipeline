# CI/CD GHCR Pipeline

[![CI/CD](https://github.com/jaiakash1656/cicd-ghcr-pipeline/actions/workflows/cicd.yml/badge.svg)](https://github.com/jaiakash1656/cicd-ghcr-pipeline/actions/workflows/cicd.yml)

Automated CI/CD pipeline (`Lint -> Test -> Build -> Publish`) using GitHub Actions to build, smoke-test, and publish a non-root Python 3.12 Flask container image to **GitHub Container Registry (`ghcr.io`)**.

## Architecture

```mermaid
flowchart LR
    A[Developer Push / PR] --> B[GitHub Actions]
    B --> C[Lint: Black & Flake8]
    C --> D["Test: Pytest (3.11, 3.12)"]
    D --> E["Build: Buildx + Smoke Test"]
    E -->|"push to main"| F["Publish: ghcr.io"]
    C -.->|"on failure"| G[Notify: GitHub Issue / Webhook]
    D -.->|"on failure"| G
    E -.->|"on failure"| G
    F -.->|"on failure"| G
```

## Secrets & Permissions Guide

- **`GITHUB_TOKEN`**: Built-in, short-lived token scoped per job. Top-level `permissions: contents: read` enforces least privilege; only `publish` requests `packages: write` and only `notify-failure` requests `issues: write`.
- **Adding Optional Secrets**: Navigate to **Settings → Secrets and variables → Actions → New repository secret**:
  - `NOTIFY_WEBHOOK_URL` *(optional)*: Webhook URL for failure alerts (passed via `env:`, never echoed).
  - `DOCKERHUB_USERNAME` / `DOCKERHUB_TOKEN` *(optional, if Docker Hub is added later)*.
- **No Hardcoded Credentials**: Zero secrets or tokens appear in code, Dockerfiles, or workflow files.

## Failure Notification & Rollback Plan

- **Failure Notification**: `notify-failure` (`if: failure()`) automatically opens a GitHub Issue with the commit SHA and run URL, and optionally POSTs to `NOTIFY_WEBHOOK_URL`.
- **Gated Publishing**: `publish` requires `needs: [test, build]` and only runs on `push` to `main`. Any lint, test, or smoke-test failure blocks image publishing.
- **Rollback**: Every build publishes an immutable short-SHA tag (e.g., `e9612e2`) alongside `latest`:
  ```bash
  # Roll back to a known-good commit SHA or immutable digest
  docker pull ghcr.io/jaiakash1656/cicd-ghcr-pipeline:<previous-sha>
  docker tag ghcr.io/jaiakash1656/cicd-ghcr-pipeline:<previous-sha> ghcr.io/jaiakash1656/cicd-ghcr-pipeline:latest
  # Or re-run the GitHub Actions workflow on a prior passing commit, or deploy by sha256 digest
  ```

## Pull & Run

```bash
docker run -p 8000:8000 ghcr.io/jaiakash1656/cicd-ghcr-pipeline:latest
```

Published package: https://github.com/jaiakash1656/cicd-ghcr-pipeline/pkgs/container/cicd-ghcr-pipeline

## Run logs

Real logs from GitHub Actions and local `ghcr.io` verification are archived in `docs/logs/`:

- [Success Run Log](docs/logs/success-run.txt) (`46853482112`)
- [Success Jobs JSON](docs/logs/success-jobs.json) (`46853482112`)
- [Pull & Run Verification](docs/logs/pull-and-run.txt)

### Passing Pipeline Excerpt (`46853482112`)

```text
Lint (Black & Flake8): success
Test (py3.11): success
Test (py3.12): success
Build & Smoke Test Container: success
Publish to GHCR: success
Notify on Failure: skipped
```

Published tags:
- `ghcr.io/jaiakash1656/cicd-ghcr-pipeline:e9612e2`
- `ghcr.io/jaiakash1656/cicd-ghcr-pipeline:latest`
- `ghcr.io/jaiakash1656/cicd-ghcr-pipeline:main`

Unauthenticated `docker pull` & `curl`:
```text
Digest: sha256:5cf43a9dccf3b04019910d6101da4bedfe1aee84547f1f60750c6360f9f5b146
Status: Downloaded newer image for ghcr.io/jaiakash1656/cicd-ghcr-pipeline:latest
{"status":"ok"}
{"message":"Hello from cicd-ghcr-pipeline!"}
```

#### Passing CI/CD Pipeline Screenshot
![Passing CI/CD Pipeline](docs/screenshots/ci-success.png)

### Failure Drill Excerpt (`46854221170`, PR #2)

- [Failure Run Log](docs/logs/failure-run.txt) (`46854221170`)
- [Failure Jobs JSON](docs/logs/failure-jobs.json) (`46854221170`)
- [Open Failing PR #2](https://github.com/jaiakash1656/cicd-ghcr-pipeline/pull/2) *(intentionally unmerged)*

```text
Lint (Black & Flake8): success
Test (py3.11): failure
Test (py3.12): failure
Notify on Failure: success
Build & Smoke Test Container: skipped
Publish to GHCR: skipped
```

#### Failure Drill Screenshot (Build & Publish Skipped)
![Failure Drill Blocking Build and Publish](docs/screenshots/ci-failure-blocked.png)
