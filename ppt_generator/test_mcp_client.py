import unittest
from mcp_client import mcp_client

class TestYahooFinanceMCPClient(unittest.TestCase):
    def test_search_ticker(self):
        print("\n[*] Testing search_ticker for 'Apple'...")
        quotes = mcp_client.search_ticker("Apple")
        self.assertIsInstance(quotes, list)
        self.assertTrue(len(quotes) > 0)
        self.assertEqual(quotes[0].get("symbol"), "AAPL")
        print(f"    Success: Resolved 'Apple' to symbol '{quotes[0].get('symbol')}'")

    def test_get_company_profile(self):
        print("\n[*] Testing get_company_profile for 'AAPL'...")
        profile = mcp_client.get_company_profile("AAPL")
        self.assertIsInstance(profile, dict)
        self.assertIn("symbol", profile)
        self.assertEqual(profile.get("symbol"), "AAPL")
        print("    Success: Retrieved profile data.")

    def test_get_stock_price(self):
        print("\n[*] Testing get_stock_price for 'AAPL'...")
        price = mcp_client.get_stock_price("AAPL")
        self.assertIsInstance(price, dict)
        self.assertIn("currentPrice", price)
        self.assertGreater(price["currentPrice"], 0)
        print(f"    Success: Stock price is {price['currentPrice']}")

    def test_get_financials(self):
        print("\n[*] Testing financial statements for 'AAPL'...")
        income = mcp_client.get_income_statement("AAPL")
        self.assertIsInstance(income, dict)
        self.assertIn("Total Revenue", income)
        
        bs = mcp_client.get_balance_sheet("AAPL")
        self.assertIsInstance(bs, dict)
        self.assertIn("Total Assets", bs)
        
        cf = mcp_client.get_cash_flow("AAPL")
        self.assertIsInstance(cf, dict)
        self.assertIn("Operating Cash Flow", cf)
        print("    Success: Retrieved statement structures successfully.")

    def test_get_historical_prices(self):
        print("\n[*] Testing get_historical_prices for 'AAPL'...")
        hist = mcp_client.get_historical_prices("AAPL", period="1mo", interval="1d")
        self.assertIsInstance(hist, list)
        self.assertTrue(len(hist) > 0)
        
        first_row = hist[0]
        self.assertIn("Open", first_row)
        self.assertIn("High", first_row)
        self.assertIn("Low", first_row)
        self.assertIn("Close", first_row)
        print(f"    Success: Retrieved {len(hist)} days of parsed history.")

if __name__ == "__main__":
    print("[*] Running Yahoo Finance MCP Client Unit Tests...")
    print("[*] Note: The Yahoo Finance MCP server must be running on port 8000 for these tests to pass.")
    unittest.main()
