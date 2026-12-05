#!/bin/bash
# ==============================================================================
# PayPulse™ Enterprise Automated Zero-Downtime Deployment Pipeline
# Author: Alex Senior (Backend Lead & Maintainer)
# Standard: POSIX Bash / set -euo pipefail
# ==============================================================================
set -euo pipefail

APP_DIR="/var/www/paypulse"
LOG_FILE="/var/log/paypulse/deploy.log"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

log "INFO: ===================================================================="
log "INFO: Initiating PayPulse automated release deployment pipeline..."
log "INFO: Executing User: $(whoami) | Host: $(hostname)"

# Gate 1: Synchronize Python Virtualenv Dependencies
if [[ -f "$APP_DIR/requirements.txt" ]]; then
    log "INFO: [Gate 1/5] Synchronizing Python virtualenv dependencies..."
    "$APP_DIR/venv/bin/pip" install -q -r "$APP_DIR/requirements.txt"
    log "INFO: Virtualenv dependencies synchronized."
fi

# Gate 2: Python Code Syntax Validation
log "INFO: [Gate 2/5] Validating Python syntax across core application modules..."
"$APP_DIR/venv/bin/python" -m py_compile "$APP_DIR/src/main.py" "$APP_DIR/src/database.py" "$APP_DIR/src/services.py"
log "INFO: All Python syntax checks passed successfully."

# Gate 3: Database Connectivity Pre-Check (Dynamic .env Sourcing)
log "INFO: [Gate 3/5] Verifying PostgreSQL database reachability..."
if [[ -f "$APP_DIR/configs/.env" ]]; then
    set -a
    source "$APP_DIR/configs/.env"
    set +a
fi
DB_PWD="${DB_PASSWORD:?DB_PASSWORD must be set in .env}"
DB_USER_VAL="${DB_USER:-paypulse_user}"
DB_NAME_VAL="${DB_NAME:-paypulse_db}"

PGPASSWORD="$DB_PWD" psql -h 127.0.0.1 -U "$DB_USER_VAL" -d "$DB_NAME_VAL" -c "SELECT 1;" > /dev/null
log "INFO: PostgreSQL database connection verified."

# Gate 4: Service Restart via Delegated Sudo
log "INFO: [Gate 4/5] Reloading paypulse.service via delegated systemctl..."
sudo /bin/systemctl restart paypulse

# Gate 5: Automated Health Check Probing (Resilient Polling Retry Loop)
log "INFO: [Gate 5/5] Probing /health endpoint to verify release status..."
MAX_RETRIES=5
DEPLOY_SUCCESS=false

for ((i=1; i<=MAX_RETRIES; i++)); do
    HTTP_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8000/health || echo "000")
    if [[ "$HTTP_STATUS" -eq 200 ]]; then
        log "SUCCESS: PayPulse deployed successfully! Health probe returned HTTP 200 OK on attempt $i."
        DEPLOY_SUCCESS=true
        break
    fi
    log "WARN: Attempt $i/$MAX_RETRIES: /health returned HTTP status $HTTP_STATUS. Waiting 1s..."
    sleep 1
done

if [[ "$DEPLOY_SUCCESS" = true ]]; then
    log "INFO: Deployment pipeline completed successfully."
    exit 0
else
    log "FATAL: Health check failed after $MAX_RETRIES attempts! Service requires manual inspection."
    exit 1
fi
