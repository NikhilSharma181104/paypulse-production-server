#!/bin/bash
# ==============================================================================
# PayPulse™ Enterprise Automated Backup & Cryptographic Checksum Pipeline
# Author: Alex Senior (Backend Lead & Maintainer)
# Standard: POSIX Bash / set -euo pipefail
# ==============================================================================
set -euo pipefail

BACKUP_DIR="/backups/paypulse"
TIMESTAMP=$(date +"%Y-%m-%d_%H-%M-%S")
SQL_DUMP="${BACKUP_DIR}/paypulse_db_${TIMESTAMP}.sql"
ARCHIVE_NAME="paypulse_backup_${TIMESTAMP}.tar.gz"
TARGET_ARCHIVE="${BACKUP_DIR}/${ARCHIVE_NAME}"

mkdir -p "$BACKUP_DIR"

# Dynamically source database credentials from .env
if [[ -f "/var/www/paypulse/configs/.env" ]]; then
    set -a
    source "/var/www/paypulse/configs/.env"
    set +a
fi
DB_PWD="${DB_PASSWORD:-PayPulseDB_2026_Secure!}"
DB_USER_VAL="${DB_USER:-paypulse_user}"
DB_NAME_VAL="${DB_NAME:-paypulse_db}"

echo "[$(date '+%Y-%m-%d %H:%M:%S')] INFO: Executing atomic pg_dump for database ${DB_NAME_VAL}..."

# Step 1: Execute atomic PostgreSQL logical dump (Plain text SQL)
PGPASSWORD="$DB_PWD" pg_dump \
    -h 127.0.0.1 \
    -U "$DB_USER_VAL" \
    -d "$DB_NAME_VAL" \
    -F p \
    -f "$SQL_DUMP"

# Ensure application log file exists to avoid tar command failure under set -e
touch /var/log/paypulse/app.log

# Step 2: Create compressed tarball of SQL dump, configs, and application logs
tar -czf "$TARGET_ARCHIVE" \
    -C "$BACKUP_DIR" "$(basename "$SQL_DUMP")" \
    -C /var/www/paypulse configs/.env \
    -C /var/log/paypulse app.log

# Clean up raw SQL dump file (it is now safely compressed inside the tarball)
rm -f "$SQL_DUMP"

# Step 3: Generate cryptographic SHA-256 integrity verification hash
sha256sum "$TARGET_ARCHIVE" > "${TARGET_ARCHIVE}.sha256"

# Step 4: Enforce 7-Day Storage Retention Policy (Purge older archives)
find "$BACKUP_DIR" -type f -name "paypulse_backup_*.tar.gz*" -mtime +7 -delete

echo "[$(date '+%Y-%m-%d %H:%M:%S')] SUCCESS: Backup created successfully: ${ARCHIVE_NAME}"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] SHA-256 Checksum: $(cat "${TARGET_ARCHIVE}.sha256" | awk '{print $1}')"
