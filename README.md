# PayPulse: Payment Gateway Simulation with CI/CD

A FastAPI and PostgreSQL service that scores payment risk, converts currency to INR, and records transactions, with Bash scripts and GitHub Actions workflows to test and deploy it on AWS EC2.

![Ubuntu](https://img.shields.io/badge/Ubuntu-24.04_LTS-E95420?style=for-the-badge&logo=ubuntu&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791?style=for-the-badge&logo=postgresql&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115.12-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Nginx](https://img.shields.io/badge/Nginx-Reverse_Proxy-009639?style=for-the-badge&logo=nginx&logoColor=white)
![Systemd](https://img.shields.io/badge/Systemd-Service-CC292B?style=for-the-badge&logo=linux&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-CI%2FCD-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)

![Dashboard](docs/images/dashboard.png)

## Features
- Charge API with Pydantic input validation and ISO-4217 currency validation (`INR`, `USD`, `EUR`, `GBP`)
- Rule-based risk scoring (0–100); transactions scoring `>= 70` are blocked with HTTP `403`
- Live FX rates via Frankfurter (`api.frankfurter.dev`) with static fallback rates if the upstream API fails
- 1.75% fee and net settlement calculation stored in PostgreSQL 16 (`ThreadedConnectionPool`)
- Operations dashboard with host CPU, RAM, and disk utilization (`psutil`), payment simulator, and transaction ledger
- `systemd` service (`NoNewPrivileges=true`), Nginx reverse proxy, `pg_dump` backup with SHA-256 verification, and log watchdog script
- GitHub Actions for CI (`bash -n`, `flake8`, `pytest`), CI-gated EC2 deployment, and tagged releases

## Architecture
![PayPulse Architecture](docs/images/architecture.png)

```mermaid
flowchart TD
  U[Browser] --> N[Nginx :80]
  N --> S[Static dashboard]
  N --> A[FastAPI :8000]
  A --> D[(PostgreSQL 16)]
  A --> F[Frankfurter FX API]
  G[GitHub Actions] -->|SSH deploy| A
```

PostgreSQL (`5432`) and Uvicorn (`8000`) bind strictly to `127.0.0.1`; only Nginx (`80`) and SSH (`22`) are exposed in the EC2 Security Group. See [docs/architecture.md](docs/architecture.md) for details.

## Technology Stack
- **Cloud Provider:** Amazon Web Services (AWS EC2 `t2.micro` / `ap-south-1`)
- **Operating System:** Ubuntu Server 24.04 LTS (Noble Numbat)
- **Backend Runtime:** Python 3.12+, FastAPI, Uvicorn ASGI (`2` workers), Pydantic
- **Relational Database:** PostgreSQL 16 (`psycopg2-binary` with `ThreadedConnectionPool`)
- **Web Server:** Nginx (Reverse Proxy & Static Asset Cache)
- **Process Supervisor:** Linux `systemd` (`paypulse.service`)
- **Automation Suite:** POSIX Bash (`scripts/deploy.sh`, `scripts/backup.sh`, `scripts/log_watchdog.sh`)
- **CI/CD Orchestration:** GitHub Actions (`ci.yml`, `cd.yml`, `release.yml`)

## API
| Method | Path | Purpose |
| :--- | :--- | :--- |
| `GET` | `/health` | Service, environment, and DB pool status |
| `POST` | `/api/v1/payments/charge` | Validate, score risk, convert to INR, and record payment |
| `GET` | `/api/v1/payments/transactions` | Retrieve recent transaction ledger |
| `GET` | `/api/v1/system/metrics` | Host CPU, RAM, and disk utilization (`psutil`) |

Interactive Swagger docs: `http://127.0.0.1:8000/api/docs` | Full reference: [docs/api.md](docs/api.md)

## Run Locally
Requires Python 3.12+ and PostgreSQL 16.

```bash
git clone https://github.com/NikhilSharma181104/paypulse-production-server
cd paypulse-production-server
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp configs/.env.example configs/.env  # edit DB credentials and secret key
psql -h 127.0.0.1 -U paypulse_user -d paypulse_db -f db/schema.sql
uvicorn src.main:app --reload
```

## Tests
```bash
PYTHONPATH=. pytest tests/ -v
```

## Documentation
- [Architecture](docs/architecture.md)
- [API Reference](docs/api.md)
- [Deployment Guide](docs/deployment.md)
- [Operations Runbook](docs/runbook.md)

## Screenshots

### Process Transaction & RBAC Matrix
![Process Transaction and RBAC Matrix](docs/images/dashboard-charge.png)

### Settled Transactions Ledger
![Settled Transactions](docs/images/dashboard-ledger.png)

### Swagger API Docs (`/api/docs`)
![Swagger UI](docs/images/swagger.png)

### GitHub Actions CI/CD
![GitHub Actions Green Runs](docs/images/ci-cd-green.jpg)

## Limitations
- Simulation only; no real money movement or card network integration
- Risk scoring uses deterministic rules, not a trained ML model
- Restarting `paypulse.service` during deploy causes a brief interruption
- Uses floats for currency math (production systems should use `Decimal`)

## Next Steps
- Full user/JWT authentication and per-request idempotency keys
- HTTPS with Let's Encrypt / Certbot on a custom domain
- `Decimal` arithmetic for financial amounts
- Containerization with Docker and automated rollback on failed deploy

## Author
Nikhil Sharma
