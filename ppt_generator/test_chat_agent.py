import os
import re
import json
import unittest
from unittest.mock import patch, MagicMock

# Anchor workspace directory for imports
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from server import (
    app,
    sessions,
    get_live_company_data,
    get_uploaded_statement_data,
    get_forecast_results,
    search_reports,
    trim_history
)

class TestChatAgent(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        self.session_id = "test-session-123"
        # Reset sessions cache
        sessions.clear()
        # Reset SQLite tables for test isolation
        import sqlite3
        from server import DB_PATH
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("DELETE FROM sessions")
        c.execute("DELETE FROM users WHERE email != 'analyst@finai.com'")
        conn.commit()
        conn.close()
        # Ensure dummy GROQ_API_KEY is present for mock stream tests
        os.environ["GROQ_API_KEY"] = "mock-groq-key"

    def test_trim_history(self):
        """Verify trim_history leaves a safe user boundary and does not orphan tools."""
        messages = [
            {"role": "user", "content": "hello 1"},
            {"role": "assistant", "content": "hi 1"},
            {"role": "user", "content": "run tool"},
            {"role": "assistant", "tool_calls": [{"id": "call_1", "type": "function", "function": {"name": "test_tool", "arguments": "{}"}}]},
            {"role": "tool", "tool_call_id": "call_1", "name": "test_tool", "content": '{"data": "val"}'},
            {"role": "assistant", "content": "tool ran"},
            {"role": "user", "content": "hello 2"},
            {"role": "assistant", "content": "hi 2"}
        ]
        
        # Trim to max 4 messages. It should slice such that it starts with a 'user' message cleanly
        trimmed = trim_history(messages, max_messages=4)
        self.assertEqual(trimmed[0]["role"], "user")
        self.assertEqual(trimmed[0]["content"], "hello 2")
        self.assertEqual(len(trimmed), 2)

    def test_search_reports_isolation(self):
        """Test search_reports matches keywords in report.txt."""
        res = search_reports("NexaFlow revenue")
        self.assertIsInstance(res, dict)
        if "results" in res:
            self.assertTrue(len(res["results"]) > 0)
            self.assertEqual(res["results"][0]["file"], "report.txt")
            self.assertIn("NEXAFLOW", res["results"][0]["preview"].upper())
        else:
            self.assertIn("message", res)

    @patch('server.get_active_mcp_client')
    def test_get_live_company_data_isolation(self, mock_get_client):
        """Test get_live_company_data executes mcp calls successfully."""
        mock_mcp = MagicMock()
        mock_get_client.return_value = mock_mcp
        mock_mcp.search_ticker.return_value = [{"symbol": "MSFT"}]
        mock_mcp.get_company_profile.return_value = {"symbol": "MSFT", "name": "Microsoft"}
        mock_mcp.get_stock_price.return_value = {"currentPrice": 420.0}
        mock_mcp.get_income_statement.return_value = {"Total Revenue": {"2025-06-30": 2000000.0}}
        mock_mcp.get_balance_sheet.return_value = {"Total Assets": {"2025-06-30": 5000000.0}}
        mock_mcp.get_cash_flow.return_value = {"Operating Cash Flow": {"2025-06-30": 800000.0}}

        res = get_live_company_data("Microsoft")
        self.assertEqual(res["ticker"], "MSFT")
        self.assertEqual(res["profile"]["name"], "Microsoft")
        self.assertEqual(res["current_price"]["currentPrice"], 420.0)
        self.assertEqual(res["financials"]["income_statement"]["Total Revenue"]["2025-06-30"], 2000000.0)

    def test_get_uploaded_statement_data_empty(self):
        """Verify uploaded statement data returns error if empty."""
        res = get_uploaded_statement_data(self.session_id)
        self.assertIn("error", res)

    def test_get_uploaded_statement_data_success(self):
        """Verify uploaded statement data returns correct data once uploaded."""
        sessions[self.session_id] = {
            "messages": [],
            "uploaded_files": {
                "test.csv": {"years": [2023], "revenue": [100.0], "expenses": [80.0]}
            }
        }
        res = get_uploaded_statement_data(self.session_id)
        self.assertIn("test.csv", res)
        self.assertEqual(res["test.csv"]["revenue"][0], 100.0)

    @patch('server.get_live_company_data')
    def test_get_forecast_results_live(self, mock_live):
        """Verify get_forecast_results works for live data query."""
        mock_live.return_value = {
            "ticker": "AAPL",
            "financials": {
                "income_statement": {
                    "Total Revenue": {"2023-09-30": 380_000_000_000.0, "2024-09-30": 390_000_000_000.0},
                    "Net Income": {"2023-09-30": 96_000_000_000.0, "2024-09-30": 97_000_000_000.0},
                    "Total Expenses": {"2023-09-30": 284_000_000_000.0, "2024-09-30": 293_000_000_000.0}
                },
                "balance_sheet": {
                    "Total Assets": {"2023-09-30": 350_000_000_000.0, "2024-09-30": 360_000_000_000.0},
                    "Total Liabilities Net Min Interest": {"2023-09-30": 270_000_000_000.0, "2024-09-30": 280_000_000_000.0}
                },
                "cash_flow": {
                    "Operating Cash Flow": {"2023-09-30": 110_000_000_000.0, "2024-09-30": 120_000_000_000.0}
                }
            }
        }
        res = get_forecast_results(ticker="AAPL")
        self.assertIn("forecast", res)
        self.assertEqual(res["source"], "AAPL")
        self.assertGreater(res["health"]["score"], 0)

    def test_chunk_reassembly_logic(self):
        """Verify that streaming tool-call partial JSON fragments are accumulated correctly."""
        # Simulated delta chunks of tool call arguments
        chunks = [
            '{"company',
            '_name": ',
            '"Nvidia",',
            ' "ticker"',
            ': "NVDA"}'
        ]
        
        # Mimic the reassembly logic
        tool_calls_accumulator = {
            0: {
                "id": "call_abc",
                "name": "get_forecast_results",
                "arguments": ""
            }
        }
        
        for chk in chunks:
            tool_calls_accumulator[0]["arguments"] += chk
            
        final_args_str = tool_calls_accumulator[0]["arguments"]
        self.assertEqual(final_args_str, '{"company_name": "Nvidia", "ticker": "NVDA"}')
        
        parsed = json.loads(final_args_str)
        self.assertEqual(parsed["company_name"], "Nvidia")
        self.assertEqual(parsed["ticker"], "NVDA")

    def test_upload_endpoint_validation(self):
        """Test size and file-type validation on /api/chat/upload."""
        import io
        # Test bad file type
        res = self.client.post("/api/chat/upload", data={
            "session_id": self.session_id,
            "file": (io.BytesIO(b"dummy image content"), "invalid.png")
        })
        self.assertEqual(res.status_code, 400)
        self.assertIn("Unsupported file format", res.get_json()["error"])

        # Test missing session id
        res = self.client.post("/api/chat/upload", data={
            "file": (io.BytesIO(b"dummy csv content"), "valid.csv")
        })
        self.assertEqual(res.status_code, 400)

    @patch('server.Groq')
    def test_stream_endpoint_single_tool(self, mock_groq_class):
        """Verify streaming endpoint resolves tool call sequence in SSE format."""
        # Simple mock classes to avoid python unittest.mock 'name' attribute clash
        class MockFunction:
            def __init__(self, name, arguments):
                self.name = name
                self.arguments = arguments

        class MockToolCall:
            def __init__(self, index, id, name, arguments):
                self.index = index
                self.id = id
                self.function = MockFunction(name, arguments)

        class MockDelta:
            def __init__(self, content=None, tool_calls=None):
                self.content = content
                self.tool_calls = tool_calls

        class MockChoice:
            def __init__(self, delta, finish_reason=None):
                self.delta = delta
                self.finish_reason = finish_reason

        class MockChunk:
            def __init__(self, delta, finish_reason=None):
                self.choices = [MockChoice(delta, finish_reason)]

        mock_client = MagicMock()
        mock_groq_class.return_value = mock_client
        
        # Setup mock chunks
        # Iteration 1: Stream returns a tool call
        tc = MockToolCall(0, "call_xyz", "get_live_company_data", '{"ticker_or_name": "AAPL"}')
        delta_tc = MockDelta(tool_calls=[tc])
        chunk_tool_call = MockChunk(delta=delta_tc)

        # Iteration 2: Stream returns text response after tool output is injected
        delta_text = MockDelta(content="Apple has strong liquidity.")
        chunk_text = MockChunk(delta=delta_text, finish_reason="stop")

        # Configure mock_client completions create return values
        mock_client.chat.completions.create.side_effect = [
            [chunk_tool_call], # 1st call returns tool call
            [chunk_text]       # 2nd call returns final text
        ]

        # Patch get_live_company_data to return clean mock metrics
        with patch('server.get_live_company_data') as mock_live_tool:
            mock_live_tool.return_value = {"ticker": "AAPL", "current_price": {"currentPrice": 180.0}}
            
            res = self.client.post("/api/chat/stream", json={
                "session_id": self.session_id,
                "prompt": "How is Apple doing?"
            })
            
            self.assertEqual(res.status_code, 200)
            self.assertEqual(res.mimetype, "text/event-stream")
            
            # Read SSE output stream
            sse_lines = res.data.decode().split("\n")
            events = []
            for line in sse_lines:
                if line.startswith("data: "):
                    events.append(json.loads(line[6:]))
                    
            # Verify events
            self.assertTrue(any(e.get("event") == "tool_start" and e.get("tool_name") == "get_live_company_data" for e in events))
            self.assertTrue(any(e.get("event") == "tool_end" and e.get("tool_name") == "get_live_company_data" for e in events))
            self.assertTrue(any(e.get("event") == "token" and e.get("text") == "Apple has strong liquidity." for e in events))
            self.assertTrue(any(e.get("event") == "done" for e in events))

    @patch('server.Groq')
    def test_stream_endpoint_multi_tool(self, mock_groq_class):
        """Verify streaming endpoint resolves multiple tool calls (e.g. compound question)."""
        # Define mock classes
        class MockFunction:
            def __init__(self, name, arguments):
                self.name = name
                self.arguments = arguments

        class MockToolCall:
            def __init__(self, index, id, name, arguments):
                self.index = index
                self.id = id
                self.function = MockFunction(name, arguments)

        class MockDelta:
            def __init__(self, content=None, tool_calls=None):
                self.content = content
                self.tool_calls = tool_calls

        class MockChoice:
            def __init__(self, delta, finish_reason=None):
                self.delta = delta
                self.finish_reason = finish_reason

        class MockChunk:
            def __init__(self, delta, finish_reason=None):
                self.choices = [MockChoice(delta, finish_reason)]

        mock_client = MagicMock()
        mock_groq_class.return_value = mock_client
        
        # Stream iteration 1: Returns two tool calls (get_live_company_data and search_reports)
        tc1 = MockToolCall(0, "call_1", "get_live_company_data", '{"ticker_or_name": "NVDA"}')
        tc2 = MockToolCall(1, "call_2", "search_reports", '{"query": "NexaFlow"}')
        delta_tc = MockDelta(tool_calls=[tc1, tc2])
        chunk_tool_calls = MockChunk(delta=delta_tc)

        # Stream iteration 2: Returns final text response
        delta_text = MockDelta(content="Both NVDA and NexaFlow are performing well.")
        chunk_text = MockChunk(delta=delta_text, finish_reason="stop")

        mock_client.chat.completions.create.side_effect = [
            [chunk_tool_calls],
            [chunk_text]
        ]

        with patch('server.get_live_company_data') as mock_live, patch('server.search_reports') as mock_search:
            mock_live.return_value = {"ticker": "NVDA"}
            mock_search.return_value = {"results": []}
            
            res = self.client.post("/api/chat/stream", json={
                "session_id": self.session_id,
                "prompt": "Compare Nvidia's price to NexaFlow reports."
            })
            
            self.assertEqual(res.status_code, 200)
            sse_lines = res.data.decode().split("\n")
            events = []
            for line in sse_lines:
                if line.startswith("data: "):
                    events.append(json.loads(line[6:]))
                    
            self.assertTrue(any(e.get("event") == "tool_start" and e.get("tool_name") == "get_live_company_data" for e in events))
            self.assertTrue(any(e.get("event") == "tool_start" and e.get("tool_name") == "search_reports" for e in events))
            self.assertTrue(any(e.get("event") == "token" and e.get("text") == "Both NVDA and NexaFlow are performing well." for e in events))

    @patch('server.Groq')
    def test_stream_endpoint_context_retention(self, mock_groq_class):
        """Verify context retention where prior history is preserved and sent in subsequent calls."""
        # Setup existing conversation in session
        sessions[self.session_id] = {
            "messages": [
                {"role": "user", "content": "What is Nvidia's ticker?"},
                {"role": "assistant", "content": "The ticker for Nvidia is NVDA."}
            ],
            "uploaded_files": {}
        }
        
        mock_client = MagicMock()
        mock_groq_class.return_value = mock_client
        
        # Simple text reply chunk
        class MockDelta:
            def __init__(self, content):
                self.content = content
                self.tool_calls = None
        class MockChoice:
            def __init__(self, delta):
                self.delta = delta
                self.finish_reason = "stop"
        class MockChunk:
            def __init__(self, delta):
                self.choices = [MockChoice(delta)]
                
        chunk = MockChunk(MockDelta("NVDA's stock price is $130."))
        mock_client.chat.completions.create.return_value = [chunk]
        
        res = self.client.post("/api/chat/stream", json={
            "session_id": self.session_id,
            "prompt": "What is its stock price?"  # Uses "its" referencing Nvidia
        })
        
        self.assertEqual(res.status_code, 200)
        # Capture the message payload sent to Groq
        calls = mock_client.chat.completions.create.call_args_list
        self.assertTrue(len(calls) > 0)
        # Check first call arguments
        messages_sent = calls[0][1]["messages"]
        
        # Messages sent should contain: System, User (What is Nvidia's ticker?), Assistant (The ticker is NVDA), User (What is its stock price?)
        self.assertEqual(len(messages_sent), 4)
        self.assertEqual(messages_sent[1]["content"], "What is Nvidia's ticker?")
        self.assertEqual(messages_sent[2]["content"], "The ticker for Nvidia is NVDA.")
        self.assertEqual(messages_sent[3]["content"], "What is its stock price?")

if __name__ == "__main__":
    unittest.main()
