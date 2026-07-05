import os
import uvicorn
from yfmcp.server import mcp

if __name__ == "__main__":
    host = os.environ.get("MCP_HOST", "127.0.0.1")
    port = int(os.environ.get("MCP_PORT", 8000))
    
    print(f"[*] Starting Yahoo Finance MCP Server (SSE) via Uvicorn...")
    print(f"[*] Endpoint: http://{host}:{port}/sse")
    print(f"[*] Messages: http://{host}:{port}/messages")
    print(f"[*] Press Ctrl+C to terminate.")
    
    # Retrieve the Starlette application instance from FastMCP
    app = mcp.sse_app()
    
    # Run the Starlette application under Uvicorn
    uvicorn.run(app, host=host, port=port)
