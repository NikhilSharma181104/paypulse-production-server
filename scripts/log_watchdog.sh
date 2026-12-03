#!/bin/bash
# ==============================================================================
# PayPulse™ Enterprise Log Surveillance Watchdog & Operational Analytics
# Author: Alex Senior (Backend Lead & Maintainer)
# Standard: POSIX Bash / set -euo pipefail
# ==============================================================================
set -euo pipefail

LOG_FILE="/var/log/paypulse/app.log"
REPORT_DIR="/reports"
DATE_TAG=$(date +"%Y-%m-%d")
REPORT_FILE="${REPORT_DIR}/incident_report_${DATE_TAG}.txt"

mkdir -p "$REPORT_DIR"

# Ensure log file exists before querying patterns
touch "$LOG_FILE"

# Count occurrences in application logs using grep
ERROR_COUNT=$(grep -c "ERROR" "$LOG_FILE" || true)
WARN_COUNT=$(grep -c "WARNING" "$LOG_FILE" || true)
SETTLED_TX_COUNT=$(grep -c "Settled:" "$LOG_FILE" || true)

cat << EOF > "$REPORT_FILE"
================================================================================
PayPulse™ Daily System Operational Health Summary (PostgreSQL & GitOps Engine)
Generated Timestamp: $(date)
Server Hostname:     $(hostname)
OS Kernel Version:   $(uname -r)
Uptime:              $(uptime -p)
================================================================================
Total Successful Transactions Committed: ${SETTLED_TX_COUNT}
Total System Warning Events:             ${WARN_COUNT}
Total Critical Internal Errors (500):    ${ERROR_COUNT}

Recent Critical Exception Signatures (Last 5 Entries):
--------------------------------------------------------------------------------
$(grep "ERROR" "$LOG_FILE" | tail -n 5 || echo "No critical exceptions logged. System operating in optimal parameters.")
================================================================================
