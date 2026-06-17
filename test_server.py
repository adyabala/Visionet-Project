# test_server.py
import json
from fastmcp import FastMCP

# Initialize the test server named "DataCollector"
mcp = FastMCP("DataCollector")

@mcp.tool()
def fetch_mock_company_mrr(company_name: str) -> str:
    """Simulates querying a financial database for MRR data."""
    # This acts as our simulated database lookup
    database_mock = {
        "cloudscale": {"Q1_MRR": 250000.0, "Q2_MRR": 340000.0, "currency": "USD"},
        "alphatech": {"Q1_MRR": 500000.0, "Q2_MRR": 480000.0, "currency": "USD"}
    }
    
    clean_name = company_name.lower().strip()
    if clean_name in database_mock:
        return json.dumps({"status": "SUCCESS", "data": database_mock[clean_name]})
    
    return json.dumps({"status": "ERROR", "message": f"Company '{company_name}' not found."})