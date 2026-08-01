import os
import re
import json
import threading
from dotenv import load_dotenv

# Load environment variables relative to the server script's directory
env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
load_dotenv(dotenv_path=env_path)
from io import BytesIO
from flask import Flask, request, jsonify, send_file, Response
from flask_cors import CORS
from groq import Groq
from html_converter import HTMLToPDFConverter, HTMLToPPTConverter
from prediction_service import (
    FinancialFileParser,
    PlaceholderForecaster,
    FinancialHealthAnalyzer,
    RiskAssessmentService,
    ConfidenceAnalyzer,
    InsightGenerator,
    RecommendationGenerator
)

app = Flask(__name__)

# Enable CORS for all origins, headers, and methods to prevent local development preflight blockages
CORS(app, resources={r"/api/*": {"origins": "*"}})

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy", "service": "HTML Converter Engine"}), 200

@app.route("/api/convert/pdf", methods=["POST"])
def convert_pdf():
    data = request.get_json() or {}
    filename = data.get("filename", "converted_document.pdf")
    
    if not filename.endswith(".pdf"):
        filename += ".pdf"
        
    try:
        out_stream = BytesIO()
        
        # If structured report data is provided, generate using native ReportLab
        if "data" in data:
            from report_generator import generate_investment_report
            generate_investment_report(data["data"], out_stream)
            success = True
        else:
            html_content = data.get("html", "")
            if not html_content.strip():
                html_content = "<html><body><h1>Empty Document</h1><p>No content was provided.</p></body></html>"
            success = HTMLToPDFConverter.convert(html_content, out_stream)
        
        if not success:
            return jsonify({"error": "Failed compiling HTML markup to PDF structure."}), 500
            
        out_stream.seek(0)
        return send_file(
            out_stream,
            mimetype="application/pdf",
            as_attachment=True,
            download_name=filename
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": f"Internal server exception during PDF compilation: {str(e)}"}), 500

@app.route("/api/convert/pptx", methods=["POST"])
def convert_pptx():
    data = request.get_json() or {}
    html_content = data.get("html", "")
    theme_name = data.get("theme", "Business")
    filename = data.get("filename", "converted_presentation.pptx")
    
    if not filename.endswith(".pptx"):
        filename += ".pptx"
        
    if not html_content.strip():
        # Handle empty/whitespace-only HTML
        html_content = "<html><body><h1>Empty Presentation</h1><p>No slide content was provided.</p></body></html>"

    try:
        converter = HTMLToPPTConverter()
        prs = converter.convert(html_content, theme_name=theme_name)
        
        out_stream = BytesIO()
        prs.save(out_stream)
        out_stream.seek(0)
        
        return send_file(
            out_stream,
            mimetype="application/vnd.openxmlformats-officedocument.presentationml.presentation",
            as_attachment=True,
            download_name=filename
        )
    except Exception as e:
        return jsonify({"error": f"Internal server exception during PPTX generation: {str(e)}"}), 500

@app.route("/api/predict/upload", methods=["POST"])
def predict_upload():
    if "file" not in request.files:
        return jsonify({"error": "No file part in request"}), 400
    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400
        
    try:
        file_bytes = file.read()
        filename_lc = file.filename.lower()
        if filename_lc.endswith(".csv"):
            data = FinancialFileParser.parse_csv(file_bytes)
        elif filename_lc.endswith(".xlsx"):
            data = FinancialFileParser.parse_xlsx(file_bytes)
        elif filename_lc.endswith(".pdf"):
            data = FinancialFileParser.parse_pdf(file_bytes)
        else:
            return jsonify({"error": "Unsupported file format. Please upload CSV, XLSX, or PDF."}), 400
            
        return jsonify({"status": "success", "data": data}), 200
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": f"Error parsing statement: {str(e)}"}), 500

@app.route("/api/predict/company", methods=["POST"])
def predict_company():
    req_data = request.get_json() or {}
    company_name = req_data.get("company_name", "Quantum Dynamics Inc.")
    
    try:
        from mcp_client import mcp_client
        from prediction_service import YahooFinanceMapper
        
        # 1. Search for ticker
        print(f"[*] Resolving ticker for company: '{company_name}'")
        quotes = mcp_client.search_ticker(company_name)
        ticker = None
        if quotes and len(quotes) > 0:
            ticker = quotes[0].get("symbol")
            print(f"[*] Resolved '{company_name}' to ticker symbol: '{ticker}'")
        else:
            ticker = company_name.strip().upper()
            print(f"[*] No quotes found. Trying direct symbol query: '{ticker}'")

        # 2. Get financials
        print(f"[*] Fetching financial statements via Yahoo Finance MCP for '{ticker}'")
        raw_financials = mcp_client.call_tool("yfinance_get_financials", {"symbol": ticker})
        
        if raw_financials and ("income_statement" in raw_financials or "balance_sheet" in raw_financials):
            data = YahooFinanceMapper.map_financials(raw_financials)
            print(f"[*] Successfully retrieved and mapped real data for '{ticker}'")
            return jsonify({"status": "success", "data": data, "ticker": ticker}), 200
        else:
            raise Exception("No financial statements returned by Yahoo Finance MCP server.")
            
    except Exception as e:
        print(f"[!] Yahoo Finance MCP fetch failed: {e}. Falling back to mock data.")
        
        h = sum(ord(c) for c in company_name)
        base_rev = 100.0 + (h % 50)
        base_exp = base_rev * 0.75
        base_cf = base_rev * 0.20
        base_asset = base_rev * 2.0
        base_liab = base_rev * 1.1
        
        years = [2023, 2024, 2025]
        revenue = [round(base_rev * 0.8, 1), round(base_rev * 0.92, 1), round(base_rev, 1)]
        expenses = [round(base_exp * 0.82, 1), round(base_exp * 0.9, 1), round(base_exp, 1)]
        net_profit = [round(r - e, 1) for r, e in zip(revenue, expenses)]
        cash_flow = [round(base_cf * 0.78, 1), round(base_cf * 0.88, 1), round(base_cf, 1)]
        assets = [round(base_asset * 0.85, 1), round(base_asset * 0.94, 1), round(base_asset, 1)]
        liabilities = [round(base_liab * 0.95, 1), round(base_liab * 0.98, 1), round(base_liab, 1)]
        
        data = {
            "years": years,
            "revenue": revenue,
            "expenses": expenses,
            "net_profit": net_profit,
            "cash_flow": cash_flow,
            "assets": assets,
            "liabilities": liabilities
        }
        
        return jsonify({"status": "success", "data": data, "fallback": True}), 200


# ==========================================
# YAHOO FINANCE MCP ENDPOINTS
# ==========================================

@app.route("/api/finance/profile", methods=["GET"])
def get_finance_profile():
    symbol = request.args.get("symbol")
    if not symbol:
        return jsonify({"error": "Missing symbol parameter"}), 400
    try:
        from mcp_client import mcp_client
        profile = mcp_client.get_company_profile(symbol)
        return jsonify({"status": "success", "data": profile}), 200
    except Exception as e:
        return jsonify({"error": f"Failed fetching profile: {str(e)}"}), 500

@app.route("/api/finance/market-data", methods=["GET"])
def get_finance_market_data():
    symbol = request.args.get("symbol")
    if not symbol:
        return jsonify({"error": "Missing symbol parameter"}), 400
    try:
        from mcp_client import mcp_client
        price = mcp_client.get_stock_price(symbol)
        return jsonify({"status": "success", "data": price}), 200
    except Exception as e:
        return jsonify({"error": f"Failed fetching market data: {str(e)}"}), 500

@app.route("/api/finance/history", methods=["GET"])
def get_finance_history():
    symbol = request.args.get("symbol")
    period = request.args.get("period", "1mo")
    interval = request.args.get("interval", "1d")
    if not symbol:
        return jsonify({"error": "Missing symbol parameter"}), 400
    try:
        from mcp_client import mcp_client
        history = mcp_client.get_historical_prices(symbol, period=period, interval=interval)
        return jsonify({"status": "success", "data": history}), 200
    except Exception as e:
        return jsonify({"error": f"Failed fetching history: {str(e)}"}), 500

@app.route("/api/finance/balance-sheet", methods=["GET"])
def get_finance_balance_sheet():
    symbol = request.args.get("symbol")
    if not symbol:
        return jsonify({"error": "Missing symbol parameter"}), 400
    try:
        from mcp_client import mcp_client
        bs = mcp_client.get_balance_sheet(symbol)
        return jsonify({"status": "success", "data": bs}), 200
    except Exception as e:
        return jsonify({"error": f"Failed fetching balance sheet: {str(e)}"}), 500

@app.route("/api/finance/income", methods=["GET"])
def get_finance_income():
    symbol = request.args.get("symbol")
    if not symbol:
        return jsonify({"error": "Missing symbol parameter"}), 400
    try:
        from mcp_client import mcp_client
        income = mcp_client.get_income_statement(symbol)
        return jsonify({"status": "success", "data": income}), 200
    except Exception as e:
        return jsonify({"error": f"Failed fetching income statement: {str(e)}"}), 500

@app.route("/api/finance/cashflow", methods=["GET"])
def get_finance_cashflow():
    symbol = request.args.get("symbol")
    if not symbol:
        return jsonify({"error": "Missing symbol parameter"}), 400
    try:
        from mcp_client import mcp_client
        cf = mcp_client.get_cash_flow(symbol)
        return jsonify({"status": "success", "data": cf}), 200
    except Exception as e:
        return jsonify({"error": f"Failed fetching cash flow statement: {str(e)}"}), 500


@app.route("/api/predict/analyze", methods=["POST"])
def predict_analyze():
    req_data = request.get_json() or {}
    historical = req_data.get("historical_data")
    period = req_data.get("period", "1 Year")
    scenario = req_data.get("scenario", "Expected")
    targets = req_data.get("targets", ["Revenue", "Expenses", "Net Profit", "Cash Flow"])
    
    if not historical or "revenue" not in historical:
        return jsonify({"error": "Missing or invalid historical data"}), 400
        
    try:
        forecaster = PlaceholderForecaster()
        forecast_expected = forecaster.forecast(historical, period, "Expected")
        forecast_conservative = forecaster.forecast(historical, period, "Conservative")
        forecast_optimistic = forecaster.forecast(historical, period, "Optimistic")
        
        active_forecast = forecast_expected
        if scenario == "Conservative":
            active_forecast = forecast_conservative
        elif scenario == "Optimistic":
            active_forecast = forecast_optimistic
            
        health = FinancialHealthAnalyzer.analyze(historical, active_forecast)
        risks = RiskAssessmentService.assess(historical, active_forecast, health)
        confidence = ConfidenceAnalyzer.analyze(historical, period)
        insights = InsightGenerator.generate(historical, active_forecast, health, period)
        recs = RecommendationGenerator.generate(health, risks)
        
        response_payload = {
            "historical_data": historical,
            "forecast": active_forecast,
            "scenarios": {
                "Expected": forecast_expected,
                "Conservative": forecast_conservative,
                "Optimistic": forecast_optimistic
            },
            "health": health,
            "risks": risks,
            "confidence": confidence,
            "insights": insights,
            "recommendations": recs
        }
        
        return jsonify({"status": "success", "data": response_payload}), 200
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": f"Error running forecast analysis: {str(e)}"}), 500

# ==========================================
# VISIONET REAL-TIME CHAT ASSISTANT SERVICE
# ==========================================

# In-memory session store & lock
sessions = {}
session_lock = threading.Lock()

# Initialize separate MCP client for chat pointing to localhost:4000 (falls back to 8000 if 4000 is down)
from mcp_client import YahooFinanceMCPClient
import urllib.request

_cached_mcp_url = None

def get_active_mcp_client():
    global _cached_mcp_url
    if _cached_mcp_url:
        return YahooFinanceMCPClient(server_url=_cached_mcp_url)

    url_4000 = "http://localhost:4000/sse"
    url_8000 = "http://localhost:8000/sse"
    custom_url = os.environ.get("MCP_SERVER_URL")
    if custom_url:
        _cached_mcp_url = custom_url
        return YahooFinanceMCPClient(server_url=custom_url)

    # Check 4000
    try:
        req = urllib.request.Request(url_4000, method="HEAD")
        with urllib.request.urlopen(req, timeout=0.3) as resp:
            if resp.status < 400:
                _cached_mcp_url = url_4000
                return YahooFinanceMCPClient(server_url=url_4000)
    except Exception:
        pass

    # Check 8000
    try:
        req = urllib.request.Request(url_8000, method="HEAD")
        with urllib.request.urlopen(req, timeout=0.3) as resp:
            if resp.status < 400:
                _cached_mcp_url = url_8000
                return YahooFinanceMCPClient(server_url=url_8000)
    except Exception:
        pass

    return YahooFinanceMCPClient(server_url=url_4000)

def get_live_company_data(ticker_or_name: str) -> dict:
    """
    Fetches live financial data (profile, stock price, income statement, balance sheet, and cash flow statement)
    for a company by its ticker symbol or company name using the Yahoo Finance MCP server.
    """
    try:
        client = get_active_mcp_client()
        ticker = ticker_or_name.strip()
        # Resolve company name to ticker if needed
        if " " in ticker or not ticker.isupper() or len(ticker) > 5:
            quotes = client.search_ticker(ticker)
            if quotes and len(quotes) > 0:
                ticker = quotes[0].get("symbol")
            else:
                ticker = "".join(c for c in ticker if c.isalnum()).upper()

        profile = client.get_company_profile(ticker)
        price = client.get_stock_price(ticker)
        income = client.get_income_statement(ticker)
        balance = client.get_balance_sheet(ticker)
        cashflow = client.get_cash_flow(ticker)

        return {
            "ticker": ticker,
            "profile": profile if profile else "No profile data found.",
            "current_price": price if price else "No price data found.",
            "financials": {
                "income_statement": income if income else {},
                "balance_sheet": balance if balance else {},
                "cash_flow": cashflow if cashflow else {}
            }
        }
    except Exception as e:
        return {"error": f"Failed fetching live company data for '{ticker_or_name}': {str(e)}"}

def get_uploaded_statement_data(session_id: str) -> dict:
    """
    Returns the parsed metrics (revenue, expenses, net profit, etc.) from financial statements
    uploaded by the user in the current session.
    """
    with session_lock:
        session = sessions.get(session_id)
        if not session or not session.get("uploaded_files"):
            return {"error": "No statement files have been uploaded in this session. Please upload a statement file (CSV, XLSX, or PDF) first."}
        return session["uploaded_files"]

def get_forecast_results(company_name: str = None, ticker: str = None, session_id: str = None) -> dict:
    """
    Runs the 8-step prediction pipeline and returns the scenario forecasting, financial health score,
    operational risks, trend confidence, recommendations, and analyst insights.
    If company_name or ticker is provided, the forecast runs on live data fetched from Yahoo Finance.
    Otherwise, it falls back to forecasting the user's uploaded statement for the current session.
    """
    try:
        historical = None
        source_name = ""

        if company_name or ticker:
            query = ticker if ticker else company_name
            live_data = get_live_company_data(query)
            if "error" in live_data:
                return {"error": f"Could not run forecast on live data: {live_data['error']}"}

            financials = live_data["financials"]
            if not financials.get("income_statement") and not financials.get("balance_sheet"):
                return {"error": f"Yahoo Finance returned empty statements for ticker '{live_data['ticker']}'."}

            from prediction_service import YahooFinanceMapper
            historical = YahooFinanceMapper.map_financials(financials)
            source_name = live_data["ticker"]
        else:
            if not session_id:
                return {"error": "Internal Error: session_id is missing."}

            uploaded = get_uploaded_statement_data(session_id)
            if "error" in uploaded:
                return {"error": f"Could not run forecast: {uploaded['error']}"}

            latest_file = list(uploaded.keys())[-1]
            historical = uploaded[latest_file]
            source_name = latest_file

        if not historical or "revenue" not in historical or len(historical["revenue"]) == 0:
            return {"error": f"Invalid historical dataset extracted for {source_name}. Ensure it contains numeric columns."}

        period = "1 Year"
        forecaster = PlaceholderForecaster()
        forecast_expected = forecaster.forecast(historical, period, "Expected")
        forecast_conservative = forecaster.forecast(historical, period, "Conservative")
        forecast_optimistic = forecaster.forecast(historical, period, "Optimistic")

        health = FinancialHealthAnalyzer.analyze(historical, forecast_expected)
        risks = RiskAssessmentService.assess(historical, forecast_expected, health)
        confidence = ConfidenceAnalyzer.analyze(historical, period)
        insights = InsightGenerator.generate(historical, forecast_expected, health, period)
        recs = RecommendationGenerator.generate(health, risks)

        return {
            "source": source_name,
            "historical_data": historical,
            "forecast": forecast_expected,
            "scenarios": {
                "Expected": forecast_expected,
                "Conservative": forecast_conservative,
                "Optimistic": forecast_optimistic
            },
            "health": health,
            "risks": risks,
            "confidence": confidence,
            "insights": insights,
            "recommendations": recs
        }
    except Exception as e:
        return {"error": f"Failed executing forecast analysis: {str(e)}"}

def search_reports(query: str) -> dict:
    """
    Searches stored reports (including report.txt in the workspace root and reports/ directory)
    for sections matching the query keyword. Returns relevant text sections.
    """
    try:
        results = []
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        candidate_files = []

        # Check report.txt in the root
        r_txt_path = os.path.join(base_dir, "report.txt")
        if os.path.exists(r_txt_path):
            candidate_files.append(r_txt_path)

        # Check reports/ directory
        reports_dir = os.path.join(base_dir, "reports")
        if os.path.exists(reports_dir):
            for f in os.listdir(reports_dir):
                if f.endswith(".txt") or f.endswith(".md"):
                    candidate_files.append(os.path.join(reports_dir, f))

        if not candidate_files:
            return {"message": "No reports are currently stored in the report database."}

        keywords = [w.lower().strip() for w in query.split() if len(w.strip()) > 2]
        if not keywords:
            keywords = [query.lower().strip()]

        for filepath in candidate_files:
            filename = os.path.basename(filepath)
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()

            sections = re.split(r'\n(?===+|\-\-+|\s*SECTION|#+)', content)
            if len(sections) <= 1:
                sections = content.split("\n\n")

            for idx, sec in enumerate(sections):
                sec_clean = sec.strip()
                if not sec_clean:
                    continue

                matches = 0
                sec_lower = sec_clean.lower()
                for kw in keywords:
                    if kw in sec_lower:
                        matches += 1

                if matches > 0:
                    results.append({
                        "file": filename,
                        "section_index": idx,
                        "relevance": matches,
                        "preview": sec_clean[:400] + ("..." if len(sec_clean) > 400 else "")
                    })

        results = sorted(results, key=lambda x: x["relevance"], reverse=True)[:5]

        if not results:
            return {"message": f"No matches found for query '{query}' in stored reports."}

        return {"results": results}
    except Exception as e:
        return {"error": f"Failed to search reports: {str(e)}"}

# OpenAI-compatible tool schemas passed to the LLM (without session_id)
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_live_company_data",
            "description": "Queries live Yahoo Finance data for a company by its ticker symbol or company name. Returns profile, stock price, and detailed income statement, balance sheet, and cash flow financials.",
            "parameters": {
                "type": "object",
                "properties": {
                    "ticker_or_name": {
                        "type": "string",
                        "description": "Ticker symbol (e.g. AAPL, NVDA) or full company name (e.g. IBM, Microsoft)."
                    }
                },
                "required": ["ticker_or_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_uploaded_statement_data",
            "description": "Retrieves the parsed financial metrics (revenue, expenses, net profit, etc.) from the statement spreadsheet or PDF uploaded by the user in this session.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_forecast_results",
            "description": "Executes the 8-step prediction pipeline. If company_name or ticker is provided, it fetches live Yahoo Finance data and runs the forecast. If they are omitted, it forecasts the user's uploaded statement for the current session.",
            "parameters": {
                "type": "object",
                "properties": {
                    "company_name": {
                        "type": "string",
                        "description": "Optional company name to run forecast on live market data."
                    },
                    "ticker": {
                        "type": "string",
                        "description": "Optional ticker symbol to run forecast on live market data."
                    }
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_reports",
            "description": "Searches stored financial reports (like report.txt) for sections or paragraphs matching a query keyword.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search keyword or phrase (e.g. 'NexaFlow revenue', 'customer churn', 'operating costs')."
                    }
                },
                "required": ["query"]
            }
        }
    }
]

def trim_history(messages, max_messages=15):
    """
    Trims the conversation history to max_messages while ensuring we don't start
    the trimmed history in the middle of a tool call / response pair.
    """
    if len(messages) <= max_messages:
        return messages

    cutoff = len(messages) - max_messages
    while cutoff < len(messages):
        msg = messages[cutoff]
        if msg.get("role") == "user":
            break
        cutoff += 1

    if cutoff >= len(messages):
        cutoff = len(messages) - max_messages
        while cutoff < len(messages) and messages[cutoff].get("role") == "tool":
            cutoff += 1

    return messages[cutoff:]

@app.route("/api/chat/upload", methods=["POST"])
def chat_upload():
    session_id = request.form.get("session_id")
    if not session_id:
        return jsonify({"error": "Missing session_id"}), 400

    if "file" not in request.files:
        return jsonify({"error": "No file part in request"}), 400
    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    filename_lc = file.filename.lower()
    allowed_extensions = (".csv", ".xlsx", ".pdf")
    if not filename_lc.endswith(allowed_extensions):
        return jsonify({"error": "Unsupported file format. Please upload CSV, XLSX, or PDF."}), 400

    # Validate file size (max 10MB)
    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    file.seek(0)
    if file_size > 10 * 1024 * 1024:
        return jsonify({"error": "File exceeds maximum size of 10MB."}), 400

    try:
        file_bytes = file.read()
        if filename_lc.endswith(".csv"):
            data = FinancialFileParser.parse_csv(file_bytes)
        elif filename_lc.endswith(".xlsx"):
            data = FinancialFileParser.parse_xlsx(file_bytes)
        elif filename_lc.endswith(".pdf"):
            data = FinancialFileParser.parse_pdf(file_bytes)

        with session_lock:
            if session_id not in sessions:
                sessions[session_id] = {"messages": [], "uploaded_files": {}}
            sessions[session_id]["uploaded_files"][file.filename] = data

        return jsonify({
            "status": "success",
            "filename": file.filename,
            "message": "File successfully uploaded and parsed for this session."
        }), 200
    except Exception as e:
        return jsonify({"error": f"Error parsing statement: {str(e)}"}), 500

@app.route("/api/chat/stream", methods=["POST"])
def chat_stream():
    data = request.get_json() or {}
    prompt = data.get("prompt")
    session_id = data.get("session_id")

    if not prompt:
        return jsonify({"error": "Missing prompt"}), 400
    if not session_id:
        return jsonify({"error": "Missing session_id"}), 400

    with session_lock:
        if session_id not in sessions:
            sessions[session_id] = {"messages": [], "uploaded_files": {}}
        session = sessions[session_id]

    def event_generator():
        system_instruction = (
            "You are a professional financial intelligence analyst assistant for Visionet.\n"
            "You have access to live Yahoo Finance data, uploaded company statements, forecasting models, and stored investment reports.\n"
            "Combine information from these sources seamlessly if needed.\n"
            "Always be precise, clear, and professional. Format outputs in nice Markdown with bullet points or tables where appropriate."
        )

        with session_lock:
            history = list(session["messages"])

        user_msg = {"role": "user", "content": prompt}
        history.append(user_msg)

        llm_messages = [{"role": "system", "content": system_instruction}] + history

        groq_api_key = os.environ.get("GROQ_API_KEY")
        if not groq_api_key:
            yield f"data: {json.dumps({'event': 'error', 'message': 'GROQ_API_KEY environment variable is missing.'})}\n\n"
            yield "data: {\"event\": \"done\"}\n\n"
            return

        client = Groq(api_key=groq_api_key)
        max_iterations = 5
        iteration = 0

        while iteration < max_iterations:
            iteration += 1
            try:
                stream = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=llm_messages,
                    tools=TOOLS,
                    tool_choice="auto",
                    stream=True
                )
            except Exception as e:
                yield f"data: {json.dumps({'event': 'error', 'message': f'Failed to call Groq API: {str(e)}'})}\n\n"
                yield "data: {\"event\": \"done\"}\n\n"
                return

            tool_calls_accumulator = {}
            assistant_content = ""
            
            for chunk in stream:
                if not chunk.choices:
                    continue
                choice = chunk.choices[0]
                delta = choice.delta

                if delta.content:
                    assistant_content += delta.content
                    yield f"data: {json.dumps({'event': 'token', 'text': delta.content})}\n\n"

                if delta.tool_calls:
                    for tc_delta in delta.tool_calls:
                        idx = tc_delta.index
                        if idx not in tool_calls_accumulator:
                            tool_calls_accumulator[idx] = {
                                "id": tc_delta.id,
                                "name": tc_delta.function.name if tc_delta.function else None,
                                "arguments": ""
                            }
                        else:
                            if tc_delta.id:
                                tool_calls_accumulator[idx]["id"] = tc_delta.id
                            if tc_delta.function and tc_delta.function.name:
                                tool_calls_accumulator[idx]["name"] = tc_delta.function.name

                        if tc_delta.function and tc_delta.function.arguments:
                            tool_calls_accumulator[idx]["arguments"] += tc_delta.function.arguments

            if tool_calls_accumulator:
                assistant_tool_call_msg = {
                    "role": "assistant",
                    "content": assistant_content if assistant_content else None,
                    "tool_calls": []
                }
                for idx in sorted(tool_calls_accumulator.keys()):
                    tc = tool_calls_accumulator[idx]
                    assistant_tool_call_msg["tool_calls"].append({
                        "id": tc["id"],
                        "type": "function",
                        "function": {
                            "name": tc["name"],
                            "arguments": tc["arguments"]
                        }
                    })

                llm_messages.append(assistant_tool_call_msg)
                history.append(assistant_tool_call_msg)

                for idx in sorted(tool_calls_accumulator.keys()):
                    tc = tool_calls_accumulator[idx]
                    tool_name = tc["name"]
                    tool_id = tc["id"]

                    yield f"data: {json.dumps({'event': 'tool_start', 'tool_name': tool_name})}\n\n"

                    try:
                        tool_args = json.loads(tc["arguments"]) if tc["arguments"] else {}
                    except Exception:
                        tool_args = {}

                    result_data = None
                    try:
                        if tool_name == "get_live_company_data":
                            result_data = get_live_company_data(**tool_args)
                        elif tool_name == "get_uploaded_statement_data":
                            result_data = get_uploaded_statement_data(session_id=session_id)
                        elif tool_name == "get_forecast_results":
                            tool_args["session_id"] = session_id
                            result_data = get_forecast_results(**tool_args)
                        elif tool_name == "search_reports":
                            result_data = search_reports(**tool_args)
                        else:
                            result_data = {"error": f"Tool '{tool_name}' not implemented."}
                    except Exception as e:
                        result_data = {"error": f"Internal execution error: {str(e)}"}

                    tool_msg = {
                        "role": "tool",
                        "tool_call_id": tool_id,
                        "name": tool_name,
                        "content": json.dumps(result_data)
                    }
                    llm_messages.append(tool_msg)
                    history.append(tool_msg)

                    yield f"data: {json.dumps({'event': 'tool_end', 'tool_name': tool_name, 'result': result_data})}\n\n"

                continue
            else:
                if assistant_content:
                    final_assistant_msg = {"role": "assistant", "content": assistant_content}
                    history.append(final_assistant_msg)

                history = trim_history(history, max_messages=15)
                with session_lock:
                    sessions[session_id]["messages"] = history
                break

        yield "data: {\"event\": \"done\"}\n\n"

    return Response(event_generator(), mimetype="text/event-stream")

if __name__ == "__main__":

    port = int(os.environ.get("PORT", 5000))
    print(f"[*] HTML Converter Engine Server starting on port {port}...")
    app.run(host="0.0.0.0", port=port, debug=True)
