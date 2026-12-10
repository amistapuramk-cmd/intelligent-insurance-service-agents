"""SQLite storage + demo seed data."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "insurance.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(reset=False):
    if reset and DB_PATH.exists():
        DB_PATH.unlink()
    conn = get_conn()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS policies (
        policy_no TEXT PRIMARY KEY, holder TEXT, type TEXT,
        coverage REAL, premium REAL, due_date TEXT, status TEXT
    );
    CREATE TABLE IF NOT EXISTS claims (
        claim_id TEXT PRIMARY KEY, policy_no TEXT, description TEXT,
        status TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """)
    if conn.execute("SELECT COUNT(*) FROM policies").fetchone()[0] == 0:
        conn.executemany("INSERT INTO policies VALUES (?,?,?,?,?,?,?)", [
            ("POL1001", "Asha Reddy", "Health", 500000, 12500, "2027-01-15", "Active"),
            ("POL1002", "Rahul Verma", "Motor", 800000, 18200, "2026-12-28", "Active"),
            ("POL1003", "Meera Nair", "Life", 5000000, 32000, "2026-11-30", "Lapsed"),
        ])
        conn.executemany("INSERT INTO claims (claim_id, policy_no, description, status) VALUES (?,?,?,?)", [
            ("CLM2001", "POL1001", "Hospitalisation - fever", "Approved"),
            ("CLM2002", "POL1002", "Rear bumper damage", "Under Review"),
        ])
    conn.commit()
    conn.close()


def next_claim_id():
    conn = get_conn()
    n = conn.execute("SELECT COUNT(*) FROM claims").fetchone()[0]
    conn.close()
    return f"CLM{2001 + n}"
