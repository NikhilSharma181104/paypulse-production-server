"""
PayPulse Enterprise Database Connection Pooling Module
Implements thread-safe psycopg2 connection pooling for PostgreSQL 16.
"""
import os
import logging
from pathlib import Path
from contextlib import contextmanager
import psycopg2
from psycopg2.pool import ThreadedConnectionPool
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

# Dynamically locate configs/.env whether executing on AWS EC2 or inside GitHub Actions CI
BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = os.getenv("ENV_FILE", str(BASE_DIR / "configs" / ".env"))
if os.path.exists(ENV_FILE):
    load_dotenv(ENV_FILE)
else:
    load_dotenv()

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "paypulse_db")
DB_USER = os.getenv("DB_USER", "paypulse_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "PayPulseDB_2026_Secure!")

# Initialize Thread-Safe Connection Pool (Min: 2, Max: 10 connections)
pg_pool = None

def init_pool():
    """Initializes or recovers the PostgreSQL ThreadedConnectionPool."""
    global pg_pool
    if pg_pool is not None and not getattr(pg_pool, "closed", False):
        return pg_pool
    try:
        pg_pool = ThreadedConnectionPool(
            minconn=2,
            maxconn=10,
            host=DB_HOST,
            port=DB_PORT,
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD
        )
        logging.info("PostgreSQL ThreadedConnectionPool initialized successfully (min: 2, max: 10).")
        return pg_pool
    except Exception as e:
        logging.critical(f"FATAL: Failed to initialize PostgreSQL connection pool: {e}")
        pg_pool = None
        return None

# Attempt initial pool initialization on module load
init_pool()

@contextmanager
def get_db_connection():
    """
    Context manager providing safe acquisition and return of database connections.
    Guarantees connections are returned to the pool even if queries raise exceptions,
    and rolls back aborted transactions to prevent connection pool pollution.
    """
    pool = init_pool()
    if not pool:
        raise RuntimeError("Database connection pool is not initialized.")
    conn = pool.getconn()
    try:
        yield conn
    except Exception:
        conn.rollback()
        raise
    finally:
        pool.putconn(conn)

def check_db_health():
    """Probes PostgreSQL responsiveness by executing a lightweight SELECT 1 query."""
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
                return "connected"
    except Exception as e:
        return f"error: {str(e)}"
