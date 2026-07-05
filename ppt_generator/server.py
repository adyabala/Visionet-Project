import os
from io import BytesIO
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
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

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"[*] HTML Converter Engine Server starting on port {port}...")
    app.run(host="0.0.0.0", port=port, debug=True)
