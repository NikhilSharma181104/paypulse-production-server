# API Reference

Base URL (via Nginx): `http://<EC2_HOST>`  
Interactive OpenAPI docs: `/api/docs`

![Swagger API Docs](images/swagger.png)

---

## 1. Health Check
`GET /health`

Returns application status, environment, uptime, and PostgreSQL pool connectivity.

**Sample Response (`200 OK`):**
```json
{
  "status": "healthy",
  "service": "paypulse-backend",
  "environment": "production",
  "engine": "PostgreSQL 16",
  "uptime_seconds": 224,
  "database": "connected",
  "version": "2.0.1-hardened",
  "timestamp": "2026-12-04T19:46:37.387103"
}
```

---

## 2. Process Payment
`POST /api/v1/payments/charge`

Validates currency (`INR`, `USD`, `EUR`, `GBP`), fetches live FX rate to INR, scores transaction risk (0–100), deducts a 1.75% fee, and stores the transaction in PostgreSQL. Transactions scoring `>= 70` (`HIGH_RISK`) are rejected with `403 Forbidden`.

**Sample Request:**
```json
{
  "customer_email": "buyer@example.com",
  "amount": 100.0,
  "currency": "USD",
  "payment_method": "credit_card"
}
```

**Sample Response (`201 Created`):**
```json
{
  "reference_id": "PAY-A4F912E0",
  "customer_email": "buyer@example.com",
  "original_amount": 100.0,
  "currency": "USD",
  "fx_rate": 83.25,
  "amount_inr": 8325.0,
  "fee": 145.69,
  "net_amount": 8179.31,
  "status": "SUCCESS",
  "risk_score": 5,
  "risk_verdict": "LOW_RISK",
  "created_at": "2026-12-04 19:46:37"
}
```

---

## 3. List Transactions
`GET /api/v1/payments/transactions?limit=50`

Returns the most recent transactions ordered by `id DESC`.

---

## 4. Host System Metrics
`GET /api/v1/system/metrics`

Returns host CPU, RAM, and disk usage percentages collected via `psutil`.
