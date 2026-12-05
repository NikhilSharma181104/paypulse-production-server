CREATE TABLE IF NOT EXISTS transactions (
    id SERIAL PRIMARY KEY,
    reference_id VARCHAR(32) UNIQUE NOT NULL,
    customer_email VARCHAR(255) NOT NULL,
    amount NUMERIC(12, 2) NOT NULL CHECK (amount > 0),
    currency VARCHAR(8) NOT NULL DEFAULT 'INR',
    fx_rate NUMERIC(12, 4) NOT NULL DEFAULT 1.0000,
    amount_inr NUMERIC(12, 2) NOT NULL,
    fee NUMERIC(12, 2) NOT NULL,
    net_amount NUMERIC(12, 2) NOT NULL,
    status VARCHAR(32) NOT NULL DEFAULT 'SUCCESS',
    risk_score INTEGER NOT NULL DEFAULT 0,
    risk_verdict VARCHAR(32) NOT NULL DEFAULT 'LOW_RISK',
    payment_method VARCHAR(32) NOT NULL DEFAULT 'credit_card',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_transactions_ref ON transactions(reference_id);
CREATE INDEX IF NOT EXISTS idx_transactions_created ON transactions(created_at DESC);
