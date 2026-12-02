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

_Real pipeline run logs, pull verification, and failure-drill evidence will be embedded below._
