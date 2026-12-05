# Architecture

PayPulse runs on a single AWS EC2 Ubuntu instance behind Nginx, `systemd`, and PostgreSQL 16, with GitHub Actions handling CI testing and SSH-based deployment.

![Architecture Diagram](images/architecture.png)

## Components and Why Each Tool Was Chosen

- **Nginx (`configs/nginx_paypulse.conf`):** Listens on port 80, serves the static HTML/CSS/JS dashboard from `frontend/`, adds security headers, and proxies `/api/` and `/health` to Uvicorn on `127.0.0.1:8000`.
- **FastAPI + Uvicorn (`configs/paypulse.service`, `src/main.py`):** Runs as 2 worker processes managed by `systemd` (`paypulse.service`) on `127.0.0.1:8000`. Chosen for clean Pydantic request validation and built-in OpenAPI docs (`/api/docs`).
- **PostgreSQL 16 (`src/database.py`, `db/schema.sql`):** Listens only on `127.0.0.1:5432`. Chosen for ACID transactions, `UNIQUE` reference IDs, and `CHECK (amount > 0)` constraints. Each Uvicorn worker maintains a `ThreadedConnectionPool` (2–10 connections).
- **Frankfurter FX API (`src/services.py`):** Fetches live ECB exchange rates (`api.frankfurter.dev`) to convert `USD`, `EUR`, and `GBP` to `INR`, falling back to static rates if the external API is unreachable.
- **Bash Automation (`scripts/`):** `deploy.sh` validates syntax, DB connectivity, and `/health` after `systemctl restart`; `backup.sh` runs `pg_dump`, compresses logs + SQL into `.tar.gz`, and writes `.sha256` checksums; `log_watchdog.sh` summarizes errors/warnings into `/reports`.
- **GitHub Actions (`.github/workflows/`):** `ci.yml` runs `bash -n`, `flake8`, and `pytest` against an ephemeral `postgres:16-alpine` service container; `cd.yml` runs after CI passes on `main` and deploys via SSH; `release.yml` creates GitHub Releases on `v*.*.*` tags.
