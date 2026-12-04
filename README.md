# PayPulse™ Enterprise Payment Gateway & Autonomous GitOps Platform
> High-availability fintech payment orchestration engine and self-healing infrastructure deployed on Amazon Web Services (AWS EC2) with automated GitHub Actions GitOps CI/CD.

![Ubuntu](https://img.shields.io/badge/Ubuntu-24.04_LTS-E95420?style=for-the-badge&logo=ubuntu&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791?style=for-the-badge&logo=postgresql&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110.0-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Nginx](https://img.shields.io/badge/Nginx-Reverse_Proxy-009639?style=for-the-badge&logo=nginx&logoColor=white)
![Systemd](https://img.shields.io/badge/Systemd-Daemon_Supervision-CC292B?style=for-the-badge&logo=linux&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-CI%2FCD-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)

---

## Executive Architectural Highlights
* **Cloud Virtualization:** Deployed on AWS EC2 Ubuntu Server with customized swap pagination to eliminate OOM spikes.
* **5-Persona RBAC & Identity Isolation:** 5 isolated Linux users across 4 functional groups (\`devops\`, \`developers\`, \`qa-team\`, \`analysts\`) with SGID workspace collaboration and scoped \`sudoers\` delegation.
* **Enterprise Persistence:** PostgreSQL 16 relational database (\`paypulse_db\`) with ACID write guarantees, \`ThreadedConnectionPool\` (2-10 connections), and automated nightly \`pg_dump\` backups with SHA-256 integrity validation.
* **External Forex & AI Risk Engine:** Live currency exchange conversion via the European Central Bank (Frankfurter API) and real-time heuristic AI fraud risk scoring.
* **Process Supervision & Edge Routing:** Daemonized under Linux \`systemd\` with kernel sandboxing (\`NoNewPrivileges=true\`) and reverse-proxied through Nginx on Port 80.
* **GitOps CI/CD Automation:** Protected \`main\` branch with mandatory code reviews, version-controlled \`.githooks/pre-commit\` secret detection, and automated GitHub Actions workflows deploying to EC2 over SSH.

---

## Live Interactive Operations Dashboard
* Real-time hardware utilization gauges (CPU, RAM, Disk occupancy polled via \`psutil\`).
* Interactive payment simulator supporting INR, USD, EUR, and GBP.
* Dynamic PostgreSQL transaction ledger with status badges and risk verdicts.
* Interactive 5-Persona RBAC permission inspector.

---

## Technology Stack
* **Cloud Provider:** Amazon Web Services (AWS EC2 \`t2.micro\` / \`ap-south-1\`)
* **Operating System:** Ubuntu Server 24.04 LTS (Noble Numbat)
* **Backend Runtime:** Python 3.12, FastAPI, Uvicorn ASGI
* **Relational Database:** PostgreSQL 16 (\`psycopg2-binary\`)
* **Web Server:** Nginx (Reverse Proxy & Static Asset Cache)
* **Process Supervisor:** Linux Systemd (\`paypulse.service\`)
* **Automation Suite:** POSIX Bash, Linux Cron
* **CI/CD Orchestration:** GitHub Actions (\`ci.yml\`, \`cd.yml\`, \`release.yml\`)

---
**Author:** Nikhil Sharma  
**Version:** \`2.0.1-ENTERPRISE-POSTGRES-GITOPS-HARDENED\`
