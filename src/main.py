"""
PayPulse™ Enterprise Core API Engine (PostgreSQL & GitOps Edition)
High-performance asynchronous payment orchestration service built on FastAPI.
"""
import os
import time
import uuid
import logging
import psutil
from datetime import datetime
from typing import List
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field
from psycopg2.extras import RealDictCursor
from src.database import get_db_connection, check_db_health
from src.validators import validate_currency
from src.services import fetch_live_fx_rate, evaluate_fraud_risk

# Configure enterprise application log routing with resilient directory fallback
LOG_PATH = os.getenv("APP_LOG_PATH", "/var/log/paypulse/app.log")
try:
    if not os.path.exists(os.path.dirname(LOG_PATH)):
        os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
    logging.basicConfig(
        filename=LOG_PATH,
        level=logging.INFO,
        format="[%(asctime)s] [%(levelname)s] [PID:%(process)d] %(message)s"
    )
except (PermissionError, FileNotFoundError, OSError):
    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s] [%(levelname)s] [PID:%(process)d] %(message)s"
    )

APP_START_TIME = time.time()

app = FastAPI(
    title="PayPulse™ Enterprise Payment Engine",
    description="High-availability asynchronous payment gateway with live Forex and AI Fraud Risk Scoring.",
    version="2.0.1",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# Enable Cross-Origin Resource Sharing (CORS) for web clients
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic Request Validation Models
class PaymentRequest(BaseModel):
    customer_email: EmailStr
    amount: float = Field(..., gt=0, description="Gross transaction amount must be greater than zero")
    currency: str = Field(default="INR", description="ISO-4217 Currency (INR, USD, EUR, GBP)")
    payment_method: str = Field(default="credit_card", description="Payment channel")

class PaymentResponse(BaseModel):
    reference_id: str
    customer_email: str
    original_amount: float
    currency: str
    fx_rate: float
    amount_inr: float
    fee: float
    net_amount: float
    status: str
    risk_score: int
    risk_verdict: str
    created_at: str

# Endpoint 1: High-Availability Health Check Probe
@app.get("/health", status_code=status.HTTP_200_OK)
def health_check():
    uptime = int(time.time() - APP_START_TIME)
    db_status = check_db_health()
    
    return {
        "status": "healthy" if db_status == "connected" else "degraded",
        "service": "paypulse-backend",
        "environment": os.getenv("ENVIRONMENT", "production"),
        "engine": "PostgreSQL 16",
        "uptime_seconds": uptime,
        "database": db_status,
        "version": "2.0.1-hardened",
        "timestamp": datetime.utcnow().isoformat()
    }

# Endpoint 2: Financial Charge Processing with AI Risk & Forex
@app.post("/api/v1/payments/charge", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
def process_payment(payment: PaymentRequest):
    if not validate_currency(payment.currency):
        raise HTTPException(status_code=400, detail=f"Unsupported currency: {payment.currency}")

    # 1. Fetch live currency conversion rate
    fx_rate = fetch_live_fx_rate(payment.currency)
    amount_inr = round(payment.amount * fx_rate, 2)

    # 2. Evaluate AI Fraud Risk
    risk_score, risk_verdict = evaluate_fraud_risk(payment.customer_email, amount_inr, payment.payment_method)
    
    if risk_verdict == "HIGH_RISK":
        logging.warning(f"SECURITY ALERT: Blocked HIGH_RISK payment attempt ({risk_score}/100) from {payment.customer_email}")
        raise HTTPException(status_code=403, detail=f"Transaction declined: AI Risk Engine flagged suspicious activity (Score: {risk_score}/100).")

    # 3. Calculate Gateway Fee (1.75%) and Net Settlement
    fee_percentage = 0.0175
    fee = round(amount_inr * fee_percentage, 2)
    net_amount = round(amount_inr - fee, 2)
    ref_id = "PAY-" + uuid.uuid4().hex[:8].upper()
    tx_status = "SUCCESS"

    # 4. Commit atomically into PostgreSQL
    try:
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    """
                    INSERT INTO transactions 
                    (reference_id, customer_email, amount, currency, fx_rate, amount_inr, fee, net_amount, status, risk_score, risk_verdict, payment_method)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING created_at;
                    """,
                    (ref_id, payment.customer_email, payment.amount, payment.currency.upper(), fx_rate, amount_inr, fee, net_amount, tx_status, risk_score, risk_verdict, payment.payment_method)
                )
                row = cur.fetchone()
                conn.commit()
                created_at = row["created_at"].strftime("%Y-%m-%d %H:%M:%S")

        logging.info(f"Settled: {ref_id} | Amount: ₹{amount_inr} INR (from {payment.amount} {payment.currency}) | Risk: {risk_verdict} ({risk_score})")
    except Exception as e:
        logging.error(f"PostgreSQL ACID Commit Error for {ref_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Database persistence transaction failure.")

    return {
        "reference_id": ref_id,
        "customer_email": payment.customer_email,
        "original_amount": payment.amount,
        "currency": payment.currency.upper(),
        "fx_rate": fx_rate,
        "amount_inr": amount_inr,
        "fee": fee,
        "net_amount": net_amount,
        "status": tx_status,
        "risk_score": risk_score,
        "risk_verdict": risk_verdict,
        "created_at": created_at
    }

# Endpoint 3: Historical Transaction Ledger Retrieval
@app.get("/api/v1/payments/transactions")
def get_transactions(limit: int = 50):
    try:
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    """
                    SELECT reference_id, customer_email, amount, currency, fx_rate, amount_inr, fee, net_amount, status, risk_score, risk_verdict, created_at
                    FROM transactions ORDER BY id DESC LIMIT %s;
                    """,
                    (limit,)
                )
                rows = cur.fetchall()
        
        return [
            {
                "reference_id": row["reference_id"],
                "customer_email": row["customer_email"],
                "amount": float(row["amount"]),
                "currency": row["currency"],
                "fx_rate": float(row["fx_rate"]),
                "amount_inr": float(row["amount_inr"]),
                "fee": float(row["fee"]),
                "net_amount": float(row["net_amount"]),
                "status": row["status"],
                "risk_score": row["risk_score"],
                "risk_verdict": row["risk_verdict"],
                "created_at": row["created_at"].strftime("%Y-%m-%d %H:%M:%S")
            }
            for row in rows
        ]
    except Exception as e:
        logging.error(f"Ledger Retrieval Error: {str(e)}")
        raise HTTPException(status_code=500, detail="Could not query transaction ledger.")

# Endpoint 4: Live Host Telemetry & Hardware Diagnostics
@app.get("/api/v1/system/metrics")
def get_system_metrics():
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    cpu_percent = psutil.cpu_percent(interval=None)
    
    return {
        "cpu_usage_percent": cpu_percent,
        "memory_used_mb": round(mem.used / (1024 * 1024), 1),
        "memory_total_mb": round(mem.total / (1024 * 1024), 1),
        "memory_percent": mem.percent,
        "disk_percent": disk.percent,
        "disk_free_gb": round(disk.free / (1024 * 1024 * 1024), 2),
        "database_engine": "PostgreSQL 16",
        "active_processes": len(psutil.pids())
    }
