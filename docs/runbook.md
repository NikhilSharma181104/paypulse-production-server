# Operations Runbook

## Service Management
```bash
sudo systemctl status paypulse
sudo systemctl restart paypulse
sudo systemctl reload nginx
```

## Viewing Logs
```bash
tail -f /var/log/paypulse/app.log
tail -f /var/log/paypulse/error.log
sudo journalctl -u paypulse -n 50 --no-pager
```

## Manual Deployment
```bash
cd /var/www/paypulse
git pull origin main
/var/www/paypulse/scripts/deploy.sh
```

## Database Backup & Restore
Create a compressed backup + SHA-256 checksum:
```bash
/var/www/paypulse/scripts/backup.sh
ls -lh /backups/paypulse/
```

Verify checksum and restore from an archive:
```bash
cd /backups/paypulse
sha256sum -c paypulse_backup_<TIMESTAMP>.tar.gz.sha256
tar -xzf paypulse_backup_<TIMESTAMP>.tar.gz
PGPASSWORD='<DB_PASSWORD>' psql -h 127.0.0.1 -U paypulse_user -d paypulse_db -f paypulse_db_<TIMESTAMP>.sql
```

## Rollback
If a deploy introduces an issue, check out the previous working commit on EC2 and run `deploy.sh`:
```bash
cd /var/www/paypulse
git log --oneline -5
git reset --hard <PREVIOUS_COMMIT_HASH>
/var/www/paypulse/scripts/deploy.sh
```
