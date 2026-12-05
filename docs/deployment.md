# Deployment Guide

## 1. Server Provisioning (AWS EC2)
- Instance: Ubuntu Server LTS (`t2.micro` or `t3.micro`), 10 GB `gp3` EBS volume, 1 GB swap file.
- Security Group (`paypulse-production-sg`): Inbound TCP `22` (SSH) and `80` (HTTP) only. Ports `5432` and `8000` are not exposed.

## 2. PostgreSQL 16 Setup
Install PostgreSQL and create the database, user, and schema:
```bash
sudo apt update && sudo apt install -y postgresql postgresql-contrib libpq-dev
sudo -u postgres psql -c "CREATE DATABASE paypulse_db;"
sudo -u postgres psql -c "CREATE USER paypulse_user WITH ENCRYPTED PASSWORD '<STRONG_PASSWORD>';"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE paypulse_db TO paypulse_user;"
PGPASSWORD='<STRONG_PASSWORD>' psql -h 127.0.0.1 -U paypulse_user -d paypulse_db -f db/schema.sql
```

## 3. Python Virtualenv & Environment File
```bash
cd /var/www/paypulse
python3 -m venv venv
./venv/bin/pip install -r requirements.txt
cp configs/.env.example configs/.env
chmod 600 configs/.env
# Edit configs/.env with your real DB_PASSWORD and SECRET_KEY
```

## 4. `systemd` Service & Nginx Reverse Proxy
```bash
sudo cp configs/paypulse.service /etc/systemd/system/paypulse.service
sudo systemctl daemon-reload
sudo systemctl enable --now paypulse

sudo cp configs/nginx_paypulse.conf /etc/nginx/sites-available/paypulse
sudo ln -sf /etc/nginx/sites-available/paypulse /etc/nginx/sites-enabled/paypulse
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t && sudo systemctl reload nginx
```

## 5. GitHub Actions CI/CD
![CI/CD Pipeline](images/cicd-pipeline.png)

Add repository secrets `EC2_HOST` and `EC2_SSH_KEY` (with the matching public key in `/home/alex-senior/.ssh/authorized_keys`). On merge to `main`, `ci.yml` runs tests; if it passes, `cd.yml` deploys to EC2 via SSH.

![GitHub Actions Green Runs](images/ci-cd-green.jpg)
