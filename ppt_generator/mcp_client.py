import os
import json
import math
import asyncio
from mcp import ClientSession
from mcp.client.sse import sse_client
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

MCP_SERVER_URL = os.environ.get("MCP_SERVER_URL", "http://127.0.0.1:8000/sse")

def sanitize_nans(val):
    """Recursively replaces NaN and Inf float values in JSON structures with 0.0."""
    if isinstance(val, dict):
        return {k: sanitize_nans(v) for k, v in val.items()}
    elif isinstance(val, list):
        return [sanitize_nans(v) for v in val]
    elif isinstance(val, float):
        if math.isnan(val) or math.isinf(val):
            return 0.0
        return val
    else:
        return val

class YahooFinanceMCPClient:
    def __init__(self, server_url=MCP_SERVER_URL):
        self.server_url = server_url

    async def _call_tool_async(self, tool_name, arguments):
        """Asynchronously connects to the SSE server, runs a session, calls the tool, and returns result."""
        async with sse_client(self.server_url) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                response = await session.call_tool(tool_name, arguments)
                return response

    def _run_async(self, coro):
        """Runs an async coroutine synchronously, executing it in a separate thread if necessary."""
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
        if loop.is_running():
            import threading
            from concurrent.futures import ThreadPoolExecutor
            with ThreadPoolExecutor(max_workers=1) as executor:
                future = executor.submit(asyncio.run, coro)
                return future.result()
        else:
            return loop.run_until_complete(coro)

    def call_tool(self, tool_name, arguments=None):
        """Synchronously calls an MCP tool and returns its parsed JSON or text content."""
        if arguments is None:
            arguments = {}
        try:
            result = self._run_async(self._call_tool_async(tool_name, arguments))
            
            # Extract content from CallToolResult
            if hasattr(result, "content") and result.content:
                text_content = result.content[0].text
            elif isinstance(result, list) and len(result) > 0:
                text_content = result[0].text
            else:
                return None
                
            try:
                parsed_json = json.loads(text_content)
                return sanitize_nans(parsed_json)
            except json.JSONDecodeError:
                return text_content
        except Exception as e:
            print(f"[MCPClient] Error calling tool {tool_name} with arguments {arguments}: {e}")
            raise e

    def search_ticker(self, query):
        """Searches for quotes matching a text query (e.g. 'Apple' -> 'AAPL')."""
        results = self.call_tool("yfinance_search", {"query": query, "search_type": "quotes"})
        if isinstance(results, list):
            return results
        if isinstance(results, dict) and "quotes" in results:
            return results["quotes"]
        return []

    def get_company_profile(self, symbol):
        """Retrieves profile, price, and business summary information for a symbol."""
        return self.call_tool("yfinance_get_ticker_info", {"symbol": symbol})

    def get_stock_price(self, symbol):
        """Exposes the current stock price and key trading indicators."""
        info = self.get_company_profile(symbol)
        if not isinstance(info, dict):
            return None
        if "Price" in info:
            return info["Price"]
        if "currentPrice" in info:
            price_keys = ["currentPrice", "previousClose", "open", "dayHigh", "dayLow", "regularMarketPreviousClose", "regularMarketOpen", "regularMarketDayLow", "regularMarketDayHigh"]
            return {k: info[k] for k in price_keys if k in info}
        # Fallback to history close
        hist = self.get_historical_prices(symbol, period="5d", interval="1d")
        if isinstance(hist, list) and len(hist) > 0:
            return {"currentPrice": hist[-1].get("Close", 0.0)}
        return None

    def get_balance_sheet(self, symbol):
        """Exposes balance sheet statements for the ticker."""
        financials = self.call_tool("yfinance_get_financials", {"symbol": symbol})
        if isinstance(financials, dict) and "balance_sheet" in financials:
            return financials["balance_sheet"]
        return {}

    def get_income_statement(self, symbol):
        """Exposes income statement records for the ticker."""
        financials = self.call_tool("yfinance_get_financials", {"symbol": symbol})
        if isinstance(financials, dict) and "income_statement" in financials:
            return financials["income_statement"]
        return {}

    def get_cash_flow(self, symbol):
        """Exposes cash flow records for the ticker."""
        financials = self.call_tool("yfinance_get_financials", {"symbol": symbol})
        if isinstance(financials, dict) and "cash_flow" in financials:
            return financials["cash_flow"]
        return {}

    def get_historical_prices(self, symbol, period="1mo", interval="1d"):
        """Exposes OHLCV historical pricing list of dictionaries parsed from markdown."""
        raw_markdown = self.call_tool("yfinance_get_price_history", {
            "symbol": symbol,
            "period": period,
            "interval": interval
        })
        if not isinstance(raw_markdown, str):
            return []
            
        return self._parse_markdown_table(raw_markdown)

    def _parse_markdown_table(self, md_text):
        """Parses Markdown tables into a list of dictionaries."""
        lines = [line.strip() for line in md_text.strip().split("\n")]
        if len(lines) < 3:
            return []
            
        headers = [h.strip() for h in lines[0].split("|")[1:-1]]
        
        data = []
        for line in lines[2:]:
            if not line.startswith("|"):
                continue
            cols = [c.strip() for c in line.split("|")[1:-1]]
            if len(cols) != len(headers):
                continue
                
            row = {}
            for h, c in zip(headers, cols):
                try:
                    row[h] = float(c.replace(",", ""))
                except ValueError:
                    row[h] = c
            data.append(row)
        return data

# Export a default singleton client instance
mcp_client = YahooFinanceMCPClient()
