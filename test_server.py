# test_server.py
import json
import os
import sqlite3
from fastmcp import FastMCP

# Initialize the test server named "DataCollector"
mcp = FastMCP("DataCollector")

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "visionet.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS company_mrr (
            company_name TEXT PRIMARY KEY,
            q1_mrr REAL,
            q2_mrr REAL,
            currency TEXT
        )
    """)
    # Seed data if empty
    cursor.execute("SELECT COUNT(*) FROM company_mrr")
    if cursor.fetchone()[0] == 0:
        cursor.executemany("""
            INSERT INTO company_mrr (company_name, q1_mrr, q2_mrr, currency)
            VALUES (?, ?, ?, ?)
        """, [
            ("cloudscale", 250000.0, 340000.0, "USD"),
            ("alphatech", 500000.0, 480000.0, "USD")
        ])
        conn.commit()
    conn.close()

# Ensure database is initialized
init_db()

@mcp.tool()
def fetch_mock_company_mrr(company_name: str) -> str:
    """Queries the SQLite financial database for MRR data."""
    clean_name = company_name.lower().strip()
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT q1_mrr, q2_mrr, currency 
        FROM company_mrr 
        WHERE LOWER(company_name) = ?
    """, (clean_name,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return json.dumps({
            "status": "SUCCESS", 
            "data": {
                "Q1_MRR": row[0],
                "Q2_MRR": row[1],
                "currency": row[2]
            }
        })
    
    return json.dumps({"status": "ERROR", "message": f"Company '{company_name}' not found."})