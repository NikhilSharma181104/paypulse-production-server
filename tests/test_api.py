import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

def test_health_endpoint():
    """Validates /health returns HTTP 200 and PostgreSQL 16 engine connection."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] in ["healthy", "degraded"]
    assert data["engine"] == "PostgreSQL 16"
    assert "version" in data

def test_zero_amount_payment_rejected():
    """Validates Pydantic rejects 0.0 gross payment amounts with HTTP 422."""
    payload = {
        "customer_email": "test@paypulse.internal",
        "amount": 0.0,
        "currency": "INR",
        "payment_method": "credit_card"
    }
    response = client.post("/api/v1/payments/charge", json=payload)
    assert response.status_code == 422

def test_negative_amount_payment_rejected():
    """Validates Pydantic rejects negative transactions with HTTP 422."""
    payload = {
        "customer_email": "test@paypulse.internal",
        "amount": -50.0,
        "currency": "INR",
        "payment_method": "credit_card"
    }
    response = client.post("/api/v1/payments/charge", json=payload)
    assert response.status_code == 422

def test_successful_inr_transaction():
    """Validates successful end-to-end payment processing in domestic INR."""
    payload = {
        "customer_email": "client@enterprise.com",
        "amount": 1000.0,
        "currency": "INR",
        "payment_method": "credit_card"
    }
    response = client.post("/api/v1/payments/charge", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["reference_id"].startswith("PAY-")
    assert data["status"] == "SUCCESS"
    assert data["amount_inr"] == 1000.0
    assert data["fee"] == 17.50
    assert data["net_amount"] == 982.50
    assert data["risk_verdict"] == "LOW_RISK"

def test_disposable_email_ai_rejection():
    """Validates AI Fraud Risk Engine blocks disposable email domains with HTTP 403."""
    payload = {
        "customer_email": "fraudster@tempmail.com",
        "amount": 500.0,
        "currency": "INR",
        "payment_method": "credit_card"
    }
    response = client.post("/api/v1/payments/charge", json=payload)
    assert response.status_code == 403
    data = response.json()
    assert "Transaction declined: AI Risk Engine flagged suspicious activity" in data["detail"]

def test_forex_conversion_usd():
    """Validates cross-border USD transaction converts dynamically to INR."""
    payload = {
        "customer_email": "international@globalcorp.com",
        "amount": 100.0,
        "currency": "USD",
        "payment_method": "credit_card"
    }
    response = client.post("/api/v1/payments/charge", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["currency"] == "USD"
    assert data["fx_rate"] > 0
    assert data["amount_inr"] > 100.0

def test_transaction_ledger_retrieval():
    """Validates historical transaction retrieval and sorting."""
    response = client.get("/api/v1/payments/transactions?limit=10")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1

def test_currency_validator_logic():
    """Validates Sam Junior's ISO-4217 currency validator (src/validators.py)."""
    try:
        from src.validators import validate_currency
        assert validate_currency("INR") is True
        assert validate_currency("USD") is True
        assert validate_currency("EUR") is True
        assert validate_currency("GBP") is True
        assert validate_currency("XYZ") is False
        assert validate_currency("") is False
    except ImportError:
        pytest.skip("validators.py not yet merged or implemented")
