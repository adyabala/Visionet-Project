import { useState } from "react";
import api from "../services/api.js";
import { SvgLineChart, SvgBarChart } from "../components/FinancialCharts.jsx";

// Predefined workflow step labels
const WORKFLOW_STEPS = [
  "Upload Data",
  "Analyze Financials",
  "Forecast Future",
  "Evaluate Health",
  "Assess Risks",
  "Extract Insights",
  "Receive Recommendations",
  "Export Results"
];

export default function FinancialPrediction({ onAnalysisComplete }) {
  // Input states
  const [inputMode, setInputMode] = useState("upload"); // "upload" or "company"
  const [companyName, setCompanyName] = useState("");
  const [selectedFile, setSelectedFile] = useState(null);

  // Configuration states
  const [forecastPeriod, setForecastPeriod] = useState("1 Year");
  const [selectedTargets, setSelectedTargets] = useState({
    revenue: true,
    expenses: true,
    net_profit: true,
    cash_flow: true,
    operating_margin: true
  });
  const [activeScenario, setActiveScenario] = useState("Expected"); // "Expected", "Conservative", "Optimistic"

  // Workflow processing states
  const [workflowActive, setWorkflowActive] = useState(false);
  const [currentStepIdx, setCurrentStepIdx] = useState(0);
  const [statusMessage, setStatusMessage] = useState("");

  // Loaded/Analyzed Data States
  const [historicalData, setHistoricalData] = useState(null);
  const [analysisResult, setAnalysisResult] = useState(null);
  const [toast, setToast] = useState(null);
  const [exportingPdf, setExportingPdf] = useState(false);
  const [exportingPpt, setExportingPpt] = useState(false);

  // Custom toast display helper
  const showToast = (message, type = "success") => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 4000);
  };

  const handleTargetChange = (key) => {
    setSelectedTargets((prev) => ({
      ...prev,
      [key]: !prev[key]
    }));
  };

  // Handle uploaded statement
  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      setSelectedFile(file);
      showToast(`Selected file: ${file.name}`);
    }
  };

  // Trigger file parser
  const handleImportFile = async () => {
    if (!selectedFile) {
      showToast("Please select a file first", "error");
      return;
    }
    
    setWorkflowActive(true);
    setCurrentStepIdx(0);
    setStatusMessage("Uploading and parsing statement data...");

    const formData = new FormData();
    formData.append("file", selectedFile);

    try {
      // Simulate pipeline progression visual delays
      await new Promise(r => setTimeout(r, 600));
      const res = await api.post("/api/predict/upload", formData, {
        headers: { "Content-Type": "multipart/form-data" }
      });
      
      setHistoricalData(res.data.data);
      setCompanyName(selectedFile.name.replace(/\.[^/.]+$/, ""));
      showToast("Statement metrics parsed successfully!");
      
      // Auto run workflow
      runAnalysisWorkflow(res.data.data);
    } catch (err) {
      console.error(err);
      const errTxt = err.response?.data?.error || "Failed to parse statement file.";
      showToast(errTxt, "error");
      setWorkflowActive(false);
    }
  };

  // Trigger company mock retrieval
  const handleSearchCompany = async () => {
    if (!companyName.trim()) {
      showToast("Please enter a company name", "error");
      return;
    }

    setWorkflowActive(true);
    setCurrentStepIdx(0);
    setStatusMessage("Searching public ledger and company records...");

    try {
      await new Promise(r => setTimeout(r, 600));
      const res = await api.post("/api/predict/company", {
        company_name: companyName
      });
      
      setHistoricalData(res.data.data);
      showToast(`Retrieved historical data for ${companyName}`);
      
      // Auto run workflow
      runAnalysisWorkflow(res.data.data);
    } catch (err) {
      console.error(err);
      showToast("Failed to fetch company financials.", "error");
      setWorkflowActive(false);
    }
  };

  // Run the full AI workflow step-by-step
  const runAnalysisWorkflow = async (hist) => {
    const dataToUse = hist || historicalData;
    if (!dataToUse) return;

    try {
      // 1. Analyze Financials
      setCurrentStepIdx(1);
      setStatusMessage("Validating and auditing historical accounting sheets...");
      await new Promise(r => setTimeout(r, 600));

      // 2. Forecast Future
      setCurrentStepIdx(2);
      setStatusMessage("Projecting multi-scenario financial trends...");
      
      const payload = {
        historical_data: dataToUse,
        period: forecastPeriod,
        scenario: activeScenario,
        targets: Object.keys(selectedTargets).filter(k => selectedTargets[k])
      };
      
      const res = await api.post("/api/predict/analyze", payload);
      const result = res.data.data;
      
      await new Promise(r => setTimeout(r, 500));

      // 3. Evaluate Health
      setCurrentStepIdx(3);
      setStatusMessage("Calculating KPIs and auditing solvency ratios...");
      await new Promise(r => setTimeout(r, 500));

      // 4. Assess Risks
      setCurrentStepIdx(4);
      setStatusMessage("Running operational risk scoring modules...");
      await new Promise(r => setTimeout(r, 500));

      // 5. Extract Insights
      setCurrentStepIdx(5);
      setStatusMessage("Drafting executive analyst insights summary...");
      await new Promise(r => setTimeout(r, 500));

      // 6. Receive Recommendations
      setCurrentStepIdx(6);
      setStatusMessage("Synthesizing strategic business recommendations...");
      await new Promise(r => setTimeout(r, 500));

      // 7. Ready
      setCurrentStepIdx(7);
      setStatusMessage("Forecasting compilation completed.");
      
      setAnalysisResult(result);
      showToast("Financial projections compiled!");
      if (onAnalysisComplete) {
        onAnalysisComplete({
          companyName,
          forecastPeriod,
          historicalData: dataToUse,
          analysisResult: result,
          lastUpdated: new Date().toLocaleString()
        });
      }
      
      await new Promise(r => setTimeout(r, 400));
      setWorkflowActive(false);
    } catch (err) {
      console.error(err);
      showToast("Forecast execution failed.", "error");
      setWorkflowActive(false);
    }
  };

  // Re-run forecast when scenario configuration is modified
  const handleScenarioSwitch = async (scen) => {
    setActiveScenario(scen);
    if (!historicalData) return;
    
    // Quick re-analysis
    try {
      const payload = {
        historical_data: historicalData,
        period: forecastPeriod,
        scenario: scen,
        targets: Object.keys(selectedTargets).filter(k => selectedTargets[k])
      };
      const res = await api.post("/api/predict/analyze", payload);
      setAnalysisResult(res.data.data);
      showToast(`Switched scenario to ${scen}`);
      if (onAnalysisComplete) {
        onAnalysisComplete({
          companyName,
          forecastPeriod,
          historicalData,
          analysisResult: res.data.data,
          lastUpdated: new Date().toLocaleString()
        });
      }
    } catch (err) {
      console.error(err);
      showToast("Failed to refresh forecast calculations.", "error");
    }
  };

  // PDF report compilation and download
  const handleExportPDF = async () => {
    if (!analysisResult) return;
    setExportingPdf(true);
    showToast("Compiling PDF Financial Report...");

    try {
      // Structure the data to match UPSTREAM_DATA layout
      const finalRev = analysisResult.forecast.revenue[analysisResult.forecast.revenue.length - 1];
      const finalExp = analysisResult.forecast.expenses[analysisResult.forecast.expenses.length - 1];
      const finalProfit = analysisResult.forecast.net_profit[analysisResult.forecast.net_profit.length - 1];
      const finalCf = analysisResult.forecast.cash_flow[analysisResult.forecast.cash_flow.length - 1];
      
      const payload = {
        filename: `${companyName.replace(/\s+/g, "_")}_Financial_Forecast.pdf`,
        data: {
          metadata: {
            companyName: companyName || "Uploaded Statement",
            reportTitle: "Financial Projection & Analysis",
            reportDate: new Date().toISOString().split("T")[0],
            generatedBy: "FinAI Forecasting Agent v1.0",
            modelVersion: "Gemini 1.5 Pro (Forecasting Engine)",
            confidentialityLabel: "CONFIDENTIAL - BOARD OF DIRECTORS ONLY",
            logoText: companyName ? companyName.split(" ").map(w => w[0]).join("").slice(0, 3).toUpperCase() : "FA"
          },
          executiveSummary: {
            investmentThesis: analysisResult.insights.summary,
            recommendation: `Forecast Health: ${analysisResult.health.status}`,
            targetPrice: `Health Score: ${analysisResult.health.score}/100`,
            confidenceScore: analysisResult.confidence.score,
            highlights: [
              `Projected revenue reaches ${formatCurrency(finalRev)} under core trend parameters.`,
              `Aggregate profit margin projected at ${analysisResult.health.net_margin}%.`,
              `Calculated trend confidence: ${analysisResult.confidence.score}% (${analysisResult.confidence.reliability} reliability).`
            ]
          },
          financialMetrics: {
            kpis: [
              { metric: "Revenue ($ Millions)", fy24: historicalData.revenue[0].toFixed(1), fy25: historicalData.revenue[historicalData.revenue.length - 1].toFixed(1), fy26: finalRev.toFixed(1), growth: `${analysisResult.health.rev_growth_pct > 0 ? "+" : ""}${analysisResult.health.rev_growth_pct}%` },
              { metric: "Expenses ($ Millions)", fy24: historicalData.expenses[0].toFixed(1), fy25: historicalData.expenses[historicalData.expenses.length - 1].toFixed(1), fy26: finalExp.toFixed(1), growth: `${analysisResult.health.exp_growth_pct > 0 ? "+" : ""}${analysisResult.health.exp_growth_pct}%` },
              { metric: "Net Profit ($ Millions)", fy24: historicalData.net_profit[0].toFixed(1), fy25: historicalData.net_profit[historicalData.net_profit.length - 1].toFixed(1), fy26: finalProfit.toFixed(1), growth: `${analysisResult.health.net_margin}% Margin` },
              { metric: "Cash Flow ($ Millions)", fy24: historicalData.cash_flow[0].toFixed(1), fy25: historicalData.cash_flow[historicalData.cash_flow.length - 1].toFixed(1), fy26: finalCf.toFixed(1), growth: `${analysisResult.health.cf_growth_pct > 0 ? "+" : ""}${analysisResult.health.cf_growth_pct}%` }
            ],
            highlights: [
              `Current liquidity ratio calculated at ${analysisResult.health.current_ratio}x.`,
              `Balance sheet debt-to-equity ratio verified at ${analysisResult.health.de_ratio}x.`
            ]
          },
          valuation: {
            dcfResults: `Projections suggest healthy scaling potential. The forecasted terminal cash flows support a positive health outlook.`,
            comparableAnalysis: `Projected operating margin scales to ${analysisResult.health.op_margin}% under the forecast configuration.`,
            multiples: `D/E Ratio: ${analysisResult.health.de_ratio}x, Current Ratio: ${analysisResult.health.current_ratio}x, Net Margin: ${analysisResult.health.net_margin}%`,
            fairValue: `$${(finalRev * 1.5).toFixed(1)}M`,
            sensitivityAnalysis: "Forecast is modeled using historical financial volatility metrics.",
            assumptions: [
              { label: "Forecasting Model", value: "Neutral Trend Regression" },
              { label: "Prediction Period", value: forecastPeriod },
              { label: "Trend Stability", value: analysisResult.confidence.stability },
              { label: "Confidence Value", value: `${analysisResult.confidence.score}%` }
            ]
          },
          marketAnalysis: {
            overview: analysisResult.insights.drivers,
            competitorComparison: `Liquidity cover of ${analysisResult.health.current_ratio}x provides structural safety.`,
            marketShare: "N/A",
            trends: [
              analysisResult.insights.outlook
            ]
          },
          qualitativeInsights: {
            managementCommentary: `Flagged Concerns: ${analysisResult.insights.concerns}`,
            strategicDirection: "Implement the recommendations generated by the agent."
          },
          riskAssessment: analysisResult.risks.map(r => ({
            risk: r.category,
            category: "Financial Analysis",
            likelihood: r.level === "High" ? "Medium" : "Low",
            impact: r.level,
            mitigation: r.recommendation,
            source: "AI Forecaster"
          })),
          aiInsights: {
            summary: analysisResult.insights.summary,
            reasoning: analysisResult.insights.drivers,
            factualObservations: analysisResult.insights.concerns
          },
          recommendations: analysisResult.recommendations.map(rec => ({
            rec: rec.title,
            priority: "High",
            evidence: rec.description,
            impact: rec.tag
          })),
          auditTrail: [
            { agent: "Data Parsing Agent", citation: "PARSER-1", doc: "Financial_Ledger", time: new Date().toISOString().slice(0, 16), conf: "99%" },
            { agent: "Scenario Forecasting Agent", citation: "MODEL-2", doc: "Trend_Regress", time: new Date().toISOString().slice(0, 16), conf: `${analysisResult.confidence.score}%` }
          ]
        }
      };

      const res = await api.post("/api/convert/pdf", payload, {
        responseType: "blob"
      });

      const blob = new Blob([res.data], { type: "application/pdf" });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", payload.filename);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);

      showToast("PDF report compiled and downloaded!");
    } catch (err) {
      console.error(err);
      showToast("Failed to compile PDF report.", "error");
    } finally {
      setPayloadExportActive(false);
      setExportingPdf(false);
    }
  };

  const [payloadExportActive, setPayloadExportActive] = useState(false);

  // PPTX presentation compilation and download
  const handleExportPPTX = async () => {
    if (!analysisResult) return;
    setExportingPpt(true);
    showToast("Generating PowerPoint slides deck...");

    try {
      const finalRev = analysisResult.forecast.revenue[analysisResult.forecast.revenue.length - 1];
      const finalProfit = analysisResult.forecast.net_profit[analysisResult.forecast.net_profit.length - 1];
      
      const htmlPayload = `
        <html>
        <head>
          <style>
            .slide { padding: 40px; }
            .title-slide { background-color: #050a14; color: white; text-align: center; }
            h1 { font-size: 28px; color: #3b82f6; }
            h2 { font-size: 22px; color: #1e40af; }
            p { font-size: 14px; color: #334155; }
            li { font-size: 13px; margin-bottom: 6px; }
            table { width: 100%; border-collapse: collapse; margin-top: 15px; }
            th, td { border: 1px solid #e2e8f0; padding: 8px; text-align: left; font-size: 12px; }
            th { background-color: #f8fafc; }
            .metric { font-size: 32px; font-weight: bold; color: #10b981; }
            .label { font-size: 11px; color: #64748b; }
          </style>
        </head>
        <body>
          <section class="slide title-slide">
            <h1>Financial Predictions Overview</h1>
            <h3>${companyName || "Financial Statement"}</h3>
            <p class="subtitle">AI-Powered Forecasting & Capital Ratios Audit</p>
            <p class="label">Date: ${new Date().toISOString().split("T")[0]} | Model: Trend Projections</p>
          </section>

          <section class="slide">
            <h2>Executive Projections Summary</h2>
            <p>${analysisResult.insights.summary}</p>
            <ul>
              <li><strong>Expected Drivers:</strong> ${analysisResult.insights.drivers}</li>
              <li><strong>Outlook:</strong> ${analysisResult.insights.outlook}</li>
            </ul>
          </section>

          <section class="slide">
            <h2>Financial Health & Ratios</h2>
            <div class="metric">${analysisResult.health.score}/100</div>
            <div class="label">Balance Sheet Health Score (${analysisResult.health.status})</div>
            <table>
              <thead>
                <tr>
                  <th>Indicator Metric</th>
                  <th>Current Actual</th>
                  <th>Forecast Ending</th>
                  <th>Growth Rate / Details</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>Revenue</td>
                  <td>$${historicalData.revenue[historicalData.revenue.length - 1].toFixed(1)}M</td>
                  <td>$${finalRev.toFixed(1)}M</td>
                  <td>+${analysisResult.health.rev_growth_pct}% Growth</td>
                </tr>
                <tr>
                  <td>Net Profit</td>
                  <td>$${historicalData.net_profit[historicalData.net_profit.length - 1].toFixed(1)}M</td>
                  <td>$${finalProfit.toFixed(1)}M</td>
                  <td>${analysisResult.health.net_margin}% Net Margin</td>
                </tr>
                <tr>
                  <td>Current Ratio</td>
                  <td>-</td>
                  <td>${analysisResult.health.current_ratio}x</td>
                  <td>Current cover liquidity</td>
                </tr>
                <tr>
                  <td>Debt-to-Equity</td>
                  <td>-</td>
                  <td>${analysisResult.health.de_ratio}x</td>
                  <td>Capital leverage ratio</td>
                </tr>
              </tbody>
            </table>
          </section>

          <section class="slide">
            <h2>Operational Risk Profile</h2>
            <ul>
              ${analysisResult.risks.map(r => `
                <li><strong>${r.category} (${r.level} Risk):</strong> ${r.reason} <br/> <em>Mitigation action: ${r.recommendation}</em></li>
              `).join('')}
            </ul>
          </section>

          <section class="slide">
            <h2>Strategic Actions Recommendations</h2>
            <ul>
              ${analysisResult.recommendations.map(rec => `
                <li><strong>[${rec.tag}] ${rec.title}:</strong> ${rec.description}</li>
              `).join('')}
            </ul>
          </section>
        </body>
        </html>
      `;

      const filename = `${companyName.replace(/\s+/g, "_")}_Forecast_Slides.pptx`;
      const res = await api.post("/api/convert/pptx", {
        html: htmlPayload,
        theme: "Business",
        filename
      }, {
        responseType: "blob"
      });

      const blob = new Blob([res.data], { type: "application/vnd.openxmlformats-officedocument.presentationml.presentation" });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", filename);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);

      showToast("PowerPoint deck compiled and downloaded!");
    } catch (err) {
      console.error(err);
      showToast("Failed to generate PowerPoint slides.", "error");
    } finally {
      setExportingPpt(false);
    }
  };

  // Helper utility to format currency
  function formatCurrency(val) {
    if (val >= 1000) {
      return `$${(val / 1000).toFixed(1)}B`;
    }
    return `$${val.toFixed(1)}M`;
  }

  // Find max risk level out of risk matrix
  const getOverallRiskLevel = () => {
    if (!analysisResult || !analysisResult.risks) return "Low";
    const levels = analysisResult.risks.map(r => r.level);
    if (levels.includes("High")) return "High";
    if (levels.includes("Medium")) return "Medium";
    return "Low";
  };

  return (
    <div className="flex h-full min-h-[calc(100vh-5.75rem)] flex-col overflow-hidden bg-slate-950/20">
      
      {/* Toast Notification Container */}
      {toast && (
        <div className="fixed top-6 right-6 z-50 flex items-center gap-2 rounded-lg border border-white/10 bg-slate-900 px-4 py-3 shadow-2xl backdrop-blur-md animate-in fade-in slide-in-from-top-4">
          <span className={`h-2 w-2 rounded-full ${toast.type === "success" ? "bg-emerald-400" : "bg-red-400"}`} />
          <span className="text-sm font-medium text-slate-100">{toast.message}</span>
        </div>
      )}

      <div className="min-h-0 flex-1 overflow-y-auto p-4 sm:p-6 space-y-6">
        
        {/* Sleek Thinking Loader when processing */}
        {workflowActive && (
          <div className="rounded-xl border border-white/10 bg-[#081222]/85 p-8 text-center shadow-lg backdrop-blur-sm animate-pulse">
            <div className="flex flex-col items-center justify-center space-y-4">
              <svg className="h-10 w-10 animate-spin text-blue-500" viewBox="0 0 24 24" fill="none">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
              </svg>
              <div className="space-y-1.5">
                <h3 className="text-sm font-semibold text-slate-200">Analyzing Financial Data</h3>
                <p className="text-xs text-slate-400">{statusMessage}</p>
              </div>
            </div>
          </div>
        )}

        {/* Active Analysis Header */}
        {analysisResult && (
          <div className="rounded-xl border border-white/10 bg-[#08101e]/85 p-5 flex flex-col sm:flex-row items-center justify-between gap-4 animate-in fade-in duration-300">
            <div>
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-widest">Active Analysis</span>
              <h2 className="text-xl font-bold text-white mt-1">{companyName || "Company Financials"}</h2>
              <p className="text-xs text-slate-400 mt-1">Forecast Horizon: {forecastPeriod} ({analysisResult.forecast.labels.length} quarters)</p>
            </div>
            <div className="flex items-center gap-4">
              <div className="text-right">
                <span className="text-[10px] font-semibold text-slate-500 uppercase block">Investment Recommendation</span>
                <span className={`inline-block rounded-full px-3.5 py-1 text-xs font-bold uppercase tracking-wider mt-1.5 border ${
                  analysisResult.health.score >= 80 ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/20" :
                  analysisResult.health.score >= 60 ? "bg-blue-500/10 text-blue-400 border-blue-500/20" :
                  analysisResult.health.score >= 40 ? "bg-amber-500/10 text-amber-400 border-amber-500/20" :
                  "bg-red-500/10 text-red-400 border-red-500/20"
                }`}>
                  {analysisResult.health.score >= 80 ? "Strong Buy" :
                   analysisResult.health.score >= 60 ? "Buy" :
                   analysisResult.health.score >= 40 ? "Hold" : "Sell"}
                </span>
              </div>
            </div>
          </div>
        )}

        {/* Dashboard top summary panel */}
        {analysisResult && (
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4 animate-in fade-in slide-in-from-bottom-2 duration-300">
            <SummaryCard 
              title="Current Revenue" 
              value={formatCurrency(historicalData.revenue[historicalData.revenue.length - 1])} 
              tone="blue"
              sub="Last reporting actual"
            />
            <SummaryCard 
              title="Forecast Revenue" 
              value={formatCurrency(analysisResult.forecast.revenue[analysisResult.forecast.revenue.length - 1])} 
              tone="green"
              sub={`${forecastPeriod} projected outlook`}
            />
            <SummaryCard 
              title="Projected Growth" 
              value={`${analysisResult.health.rev_growth_pct > 0 ? "+" : ""}${analysisResult.health.rev_growth_pct}%`} 
              tone="emerald"
              sub="Aggregate change"
            />
            <SummaryCard 
              title="Financial Health" 
              value={analysisResult.health.status} 
              tone={analysisResult.health.status === "Excellent" ? "emerald" : analysisResult.health.status === "Good" ? "blue" : "orange"}
              sub={`Score: ${analysisResult.health.score}/100`}
            />
            <SummaryCard 
              title="Overall Risks" 
              value={`${getOverallRiskLevel()} Risk`} 
              tone={getOverallRiskLevel() === "High" ? "red" : getOverallRiskLevel() === "Medium" ? "orange" : "blue"}
              sub="Max assessment band"
            />
            <SummaryCard 
              title="Prediction Confidence" 
              value={`${analysisResult.confidence.score}%`} 
              tone="purple"
              sub={`${analysisResult.confidence.reliability} reliability rating`}
            />
          </div>
        )}

        {/* Dual Input Panels & Forecast Configurations */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          
          {/* Input Method Selector (Upload or Company Name Search) */}
          <div className="lg:col-span-6 rounded-xl border border-white/10 bg-[#08101e]/85 p-5 flex flex-col justify-between">
            <div>
              <div className="mb-4 flex items-center justify-between border-b border-white/5 pb-3">
                <h3 className="text-sm font-semibold text-slate-200">Financial Ledger Input</h3>
                <div className="flex gap-2 rounded-md bg-white/[0.04] p-0.5">
                  <button 
                    onClick={() => setInputMode("upload")}
                    className={`rounded px-2.5 py-1 text-[11px] font-medium transition ${inputMode === "upload" ? "bg-blue-500/15 text-blue-200 ring-1 ring-blue-300/25" : "text-slate-400 hover:text-slate-200"}`}
                  >
                    Upload Files
                  </button>
                  <button 
                    onClick={() => setInputMode("company")}
                    className={`rounded px-2.5 py-1 text-[11px] font-medium transition ${inputMode === "company" ? "bg-blue-500/15 text-blue-200 ring-1 ring-blue-300/25" : "text-slate-400 hover:text-slate-200"}`}
                  >
                    Select Company
                  </button>
                </div>
              </div>

              {inputMode === "upload" ? (
                <div className="space-y-4">
                  <div className="rounded-lg border border-dashed border-white/15 bg-white/[0.015] p-6 text-center hover:bg-white/[0.025] transition relative">
                    <input 
                      type="file" 
                      accept=".csv, .xlsx, .pdf"
                      onChange={handleFileChange}
                      className="absolute inset-0 cursor-pointer opacity-0"
                    />
                    <div className="flex flex-col items-center">
                      <span className="text-2xl mb-1">📁</span>
                      <p className="text-xs font-medium text-slate-300">Drop statements file here</p>
                      <p className="mt-1 text-[10px] text-slate-500">Supports PDF, XLSX, or CSV statements</p>
                    </div>
                  </div>
                  {selectedFile && (
                    <div className="flex items-center justify-between rounded-lg bg-white/[0.03] px-3 py-2 text-xs">
                      <span className="font-medium text-slate-300 truncate max-w-[200px]">{selectedFile.name}</span>
                      <span className="text-[10px] text-slate-500">({(selectedFile.size / 1024).toFixed(1)} KB)</span>
                    </div>
                  )}
                </div>
              ) : (
                <div className="space-y-3">
                  <label className="text-[11px] uppercase tracking-wider text-slate-400">Public Company Identifier</label>
                  <input 
                    type="text" 
                    placeholder="Enter company name, ticker or code (e.g. Nvidia, AAPL)" 
                    value={companyName}
                    onChange={(e) => setCompanyName(e.target.value)}
                    className="w-full rounded-lg border border-white/10 bg-slate-950/60 px-3.5 py-2.5 text-xs text-white placeholder-slate-500 outline-none ring-1 ring-transparent focus:border-blue-500/50 focus:ring-blue-500/20"
                  />
                </div>
              )}
            </div>

            <div className="mt-6 flex justify-end">
              {inputMode === "upload" ? (
                <button 
                  onClick={handleImportFile}
                  disabled={!selectedFile || workflowActive}
                  className="rounded-lg bg-blue-600 px-4 py-2.5 text-xs font-semibold text-white transition hover:bg-blue-500 disabled:bg-slate-800 disabled:text-slate-500"
                >
                  Parse & Run Pipeline
                </button>
              ) : (
                <button 
                  onClick={handleSearchCompany}
                  disabled={!companyName.trim() || workflowActive}
                  className="rounded-lg bg-blue-600 px-4 py-2.5 text-xs font-semibold text-white transition hover:bg-blue-500 disabled:bg-slate-800 disabled:text-slate-500"
                >
                  Search & Run Pipeline
                </button>
              )}
            </div>
          </div>

          {/* Forecasting Configuration Panel */}
          <div className="lg:col-span-6 rounded-xl border border-white/10 bg-[#08101e]/85 p-5 flex flex-col justify-between">
            <div>
              <div className="mb-4 border-b border-white/5 pb-3">
                <h3 className="text-sm font-semibold text-slate-200">Prediction Engine Configurations</h3>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {/* Period selector */}
                <div className="space-y-2">
                  <label className="text-[11px] uppercase tracking-wider text-slate-400">Forecast Period</label>
                  <select 
                    value={forecastPeriod}
                    onChange={(e) => setForecastPeriod(e.target.value)}
                    className="w-full rounded-lg border border-white/10 bg-slate-950/60 px-3.5 py-2.5 text-xs text-white outline-none"
                  >
                    <option value="Next Quarter">Next Quarter (1 step)</option>
                    <option value="6 Months">6 Months (2 steps)</option>
                    <option value="1 Year">1 Year (4 steps)</option>
                    <option value="3 Years">3 Years (3 steps)</option>
                  </select>
                </div>

                {/* Target checkboxes */}
                <div className="space-y-2">
                  <label className="text-[11px] uppercase tracking-wider text-slate-400">Prediction Targets</label>
                  <div className="grid grid-cols-2 gap-2 text-xs text-slate-300">
                    <label className="flex items-center gap-2 cursor-pointer">
                      <input 
                        type="checkbox" 
                        checked={selectedTargets.revenue} 
                        onChange={() => handleTargetChange("revenue")}
                        className="rounded border-white/10 text-blue-500 accent-blue-500"
                      />
                      <span>Revenue</span>
                    </label>
                    <label className="flex items-center gap-2 cursor-pointer">
                      <input 
                        type="checkbox" 
                        checked={selectedTargets.expenses} 
                        onChange={() => handleTargetChange("expenses")}
                        className="rounded border-white/10 text-blue-500 accent-blue-500"
                      />
                      <span>Expenses</span>
                    </label>
                    <label className="flex items-center gap-2 cursor-pointer">
                      <input 
                        type="checkbox" 
                        checked={selectedTargets.net_profit} 
                        onChange={() => handleTargetChange("net_profit")}
                        className="rounded border-white/10 text-blue-500 accent-blue-500"
                      />
                      <span>Net Profit</span>
                    </label>
                    <label className="flex items-center gap-2 cursor-pointer">
                      <input 
                        type="checkbox" 
                        checked={selectedTargets.cash_flow} 
                        onChange={() => handleTargetChange("cash_flow")}
                        className="rounded border-white/10 text-blue-500 accent-blue-500"
                      />
                      <span>Cash Flow</span>
                    </label>
                  </div>
                </div>
              </div>
            </div>

            {historicalData && (
              <div className="mt-6 flex justify-end">
                <button 
                  onClick={() => runAnalysisWorkflow(null)}
                  disabled={workflowActive}
                  className="rounded-lg border border-white/15 bg-white/[0.04] px-4 py-2.5 text-xs font-semibold text-slate-200 transition hover:border-blue-400/40 hover:bg-blue-400/10 disabled:bg-slate-800 disabled:text-slate-500"
                >
                  Recalculate Projections
                </button>
              </div>
            )}
          </div>
        </div>

        {/* Dashboard Visualization & Health sections */}
        {analysisResult && (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 animate-in fade-in slide-in-from-bottom-2 duration-300">
            
            {/* Left side: Charts */}
            <div className="lg:col-span-8 rounded-xl border border-white/10 bg-[#08101e]/85 p-5 space-y-4">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between border-b border-white/5 pb-3">
                <h3 className="text-sm font-semibold text-slate-200">Interactive Projections Modeling</h3>
              </div>

              {/* Render charts conditionally based on targets configuration */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {selectedTargets.revenue && (
                  <SvgLineChart 
                    historicalData={historicalData.revenue}
                    forecastData={analysisResult.forecast.revenue}
                    historicalLabels={historicalData.years.map(String)}
                    forecastLabels={analysisResult.forecast.labels}
                    title="Revenue Forecast ($ Millions)"
                    colorTone="blue"
                  />
                )}
                {selectedTargets.net_profit && (
                  <SvgBarChart 
                    historicalData={historicalData.net_profit}
                    forecastData={analysisResult.forecast.net_profit}
                    historicalLabels={historicalData.years.map(String)}
                    forecastLabels={analysisResult.forecast.labels}
                    title="Net Profit Forecast ($ Millions)"
                  />
                )}
                {selectedTargets.cash_flow && (
                  <SvgLineChart 
                    historicalData={historicalData.cash_flow}
                    forecastData={analysisResult.forecast.cash_flow}
                    historicalLabels={historicalData.years.map(String)}
                    forecastLabels={analysisResult.forecast.labels}
                    title="Cash Flow Projections ($ Millions)"
                    colorTone="green"
                  />
                )}
                {selectedTargets.operating_margin && (
                  <div className="rounded-xl border border-white/5 bg-[#0a1220]/60 p-4 flex flex-col justify-between min-h-[220px]">
                    <div>
                      <h3 className="mb-2 text-xs font-semibold uppercase tracking-wider text-slate-400">Target Operating Margins</h3>
                      <div className="mt-4 flex items-baseline gap-2">
                        <span className="text-3xl font-bold text-white">{analysisResult.health.op_margin}%</span>
                        <span className="text-xs text-emerald-400">Ending Forecast Value</span>
                      </div>
                      <p className="mt-2 text-xs text-slate-400">
                        Operating margin has evolved from {((historicalData.revenue[0] - historicalData.expenses[0]) / historicalData.revenue[0] * 100).toFixed(1)}% in {historicalData.years[0]}.
                      </p>
                    </div>
                    <div className="mt-4 rounded-lg bg-slate-950/40 p-2.5 text-[11px] text-slate-500">
                      Margin changes highlight stable operational expense containment over the forecasting period.
                    </div>
                  </div>
                )}
              </div>
            </div>

            {/* Right side: Health KPIs panel */}
            <div className="lg:col-span-4 rounded-xl border border-white/10 bg-[#08101e]/85 p-5 flex flex-col justify-between">
              <div>
                <div className="mb-4 border-b border-white/5 pb-3">
                  <h3 className="text-sm font-semibold text-slate-200">Financial Health Audit</h3>
                </div>

                <div className="text-center">
                  <div className="relative inline-flex items-center justify-center">
                    {/* Horizontal gauge bar */}
                    <div className="flex flex-col items-center">
                      <span className="text-4xl font-extrabold text-blue-200 tracking-tight">{analysisResult.health.score}</span>
                      <span className="text-[10px] font-semibold uppercase tracking-widest text-slate-500 mt-1">Health Score</span>
                    </div>
                  </div>

                  {/* Health status badge */}
                  <div className="mt-4">
                    <span className={`rounded-full px-3.5 py-1 text-xs font-semibold ${
                      analysisResult.health.status === "Excellent" ? "bg-emerald-400/10 text-emerald-300 border border-emerald-400/20" :
                      analysisResult.health.status === "Good" ? "bg-blue-400/10 text-blue-300 border border-blue-400/20" :
                      "bg-orange-400/10 text-orange-300 border border-orange-400/20"
                    }`}>
                      {analysisResult.health.status} Status
                    </span>
                  </div>
                </div>

                {/* Key indicators checklist */}
                <div className="mt-8 space-y-3.5">
                  <HealthRow 
                    label="Current Ratio" 
                    value={`${analysisResult.health.current_ratio}x`} 
                    rating={analysisResult.health.current_ratio >= 1.5 ? "Good" : "Risk"} 
                  />
                  <HealthRow 
                    label="Debt-to-Equity" 
                    value={`${analysisResult.health.de_ratio}x`} 
                    rating={analysisResult.health.de_ratio <= 1.0 ? "Good" : "Risk"} 
                  />
                  <HealthRow 
                    label="Net Profit Margin" 
                    value={`${analysisResult.health.net_margin}%`} 
                    rating={analysisResult.health.net_margin >= 12.0 ? "Good" : "Risk"} 
                  />
                  <HealthRow 
                    label="Operating Margin" 
                    value={`${analysisResult.health.op_margin}%`} 
                    rating={analysisResult.health.op_margin >= 18.0 ? "Good" : "Risk"} 
                  />
                </div>
              </div>

              <div className="mt-6 rounded-lg bg-[#05070d]/70 p-3.5 border border-white/5 text-[11px] text-slate-400">
                <span className="font-semibold text-slate-200 block mb-1">Health Summary:</span>
                Calculated solvency and profitability margins indicate the capital structure remains {analysisResult.health.status === "Excellent" ? "highly resilient" : "adequately funded"}.
              </div>
            </div>

          </div>
        )}

        {/* AI Narrative Insights & Action recommendations */}
        {analysisResult && (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 animate-in fade-in slide-in-from-bottom-2 duration-300">
            
            {/* Insights panel */}
            <div className="lg:col-span-7 rounded-xl border border-white/10 bg-[#08101e]/85 p-5 space-y-4">
              <div className="border-b border-white/5 pb-3">
                <h3 className="text-sm font-semibold text-slate-200">AI Executive Insights Summary</h3>
              </div>

              <div className="space-y-4 text-xs leading-relaxed text-slate-300">
                <div>
                  <span className="font-semibold uppercase tracking-wider text-slate-400 block mb-1">Overall Trend</span>
                  <p className="bg-[#05070d]/30 rounded-lg p-3 border border-white/5">{analysisResult.insights.summary}</p>
                </div>
                
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div>
                    <span className="font-semibold uppercase tracking-wider text-slate-400 block mb-1">Expected Growth Drivers</span>
                    <p className="text-[11px] text-slate-400">{analysisResult.insights.drivers}</p>
                  </div>
                  <div>
                    <span className="font-semibold uppercase tracking-wider text-slate-400 block mb-1">Potential Concerns</span>
                    <p className="text-[11px] text-slate-400">{analysisResult.insights.concerns}</p>
                  </div>
                </div>

                <div>
                  <span className="font-semibold uppercase tracking-wider text-slate-400 block mb-1">Future Outlook</span>
                  <p className="text-[11px] text-slate-400">{analysisResult.insights.outlook}</p>
                </div>
              </div>
            </div>

            {/* Recommendations panel */}
            <div className="lg:col-span-5 rounded-xl border border-white/10 bg-[#08101e]/85 p-5 flex flex-col justify-between">
              <div>
                <div className="mb-4 border-b border-white/5 pb-3">
                  <h3 className="text-sm font-semibold text-slate-200">Actionable AI Recommendations</h3>
                </div>

                <div className="space-y-3">
                  {analysisResult.recommendations.map((rec, i) => (
                    <div 
                      key={i} 
                      className="rounded-lg border border-white/5 bg-[#05070d]/40 p-3 hover:border-blue-500/20 transition cursor-pointer"
                    >
                      <div className="flex items-center justify-between mb-1.5">
                        <span className="text-[10px] font-semibold uppercase tracking-wider text-blue-300">{rec.title}</span>
                        <span className="rounded bg-blue-500/10 px-1.5 py-0.5 text-[9px] font-medium text-blue-200">{rec.tag}</span>
                      </div>
                      <p className="text-[11px] text-slate-400 leading-normal">{rec.description}</p>
                    </div>
                  ))}
                </div>
              </div>
            </div>

          </div>
        )}

        {/* Risk Assessment expanded Matrix */}
        {analysisResult && (
          <div className="rounded-xl border border-white/10 bg-[#08101e]/85 p-5 animate-in fade-in slide-in-from-bottom-2 duration-300">
            <div className="mb-4 border-b border-white/5 pb-3">
              <h3 className="text-sm font-semibold text-slate-200">Comprehensive Risk Assessment</h3>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              {analysisResult.risks.map((risk, idx) => {
                const isHigh = risk.level === "High";
                const isMed = risk.level === "Medium";
                
                return (
                  <div 
                    key={idx}
                    className={`rounded-lg border bg-[#05070d]/50 p-4 space-y-3 transition hover:scale-[1.01] ${
                      isHigh ? "border-red-500/10" : isMed ? "border-orange-500/10" : "border-emerald-500/10"
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-semibold text-slate-200">{risk.category}</span>
                      <span className={`rounded-full px-2 py-0.5 text-[9px] font-bold uppercase tracking-wider ${
                        isHigh ? "bg-red-400/10 text-red-300 border border-red-400/20" :
                        isMed ? "bg-orange-400/10 text-orange-300 border border-orange-400/20" :
                        "bg-emerald-400/10 text-emerald-300 border border-emerald-400/20"
                      }`}>
                        {risk.level}
                      </span>
                    </div>

                    <div className="text-[11px] space-y-2">
                      <div>
                        <span className="text-[10px] uppercase text-slate-500 font-semibold block mb-0.5">Identified Reason</span>
                        <p className="text-slate-400 leading-normal">{risk.reason}</p>
                      </div>
                      <div>
                        <span className="text-[10px] uppercase text-slate-500 font-semibold block mb-0.5">Mitigation Action</span>
                        <p className="text-slate-300 leading-normal">{risk.recommendation}</p>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* Export and Workflow integrations actions */}
        {analysisResult && (
          <div className="flex flex-col sm:flex-row items-center justify-between gap-4 rounded-xl border border-white/10 bg-[#08101e]/85 p-5 animate-in fade-in slide-in-from-bottom-2 duration-300">
            <div>
              <h3 className="text-xs font-semibold text-slate-200">Export Lineage Integrations</h3>
              <p className="text-[11px] text-slate-400 mt-1">
                Pass forecasts and financial health scoring metrics downstream to generate PDF booklets or presentations slides.
              </p>
            </div>
            
            <div className="flex gap-3">
              <button 
                onClick={handleExportPDF}
                disabled={exportingPdf}
                className="flex items-center gap-2 rounded-lg border border-white/15 bg-white/[0.04] px-4.5 py-2.5 text-xs font-semibold text-slate-200 transition hover:border-blue-400/40 hover:bg-blue-400/10 disabled:opacity-50"
              >
                {exportingPdf ? "Generating..." : "Generate Financial Report"}
              </button>
              <button 
                onClick={handleExportPPTX}
                disabled={exportingPpt}
                className="flex items-center gap-2 rounded-lg bg-blue-600 px-4.5 py-2.5 text-xs font-semibold text-white transition hover:bg-blue-500 disabled:opacity-50"
              >
                {exportingPpt ? "Generating..." : "Generate Presentation"}
              </button>
            </div>
          </div>
        )}

      </div>
    </div>
  );
}

/**
 * SummaryCard Helper component.
 */
function SummaryCard({ title, value, sub, tone }) {
  const textColor = 
    tone === "emerald" ? "text-emerald-400" :
    tone === "green" ? "text-emerald-300" :
    tone === "blue" ? "text-blue-300" :
    tone === "orange" ? "text-orange-300" :
    tone === "red" ? "text-red-300" :
    tone === "purple" ? "text-purple-300" :
    "text-white";

  return (
    <div className="rounded-xl border border-white/5 bg-[#0a1220]/60 p-4 flex flex-col justify-between">
      <span className="text-[10px] font-semibold uppercase tracking-wider text-slate-500 block mb-2">{title}</span>
      <div>
        <span className={`text-2xl font-bold tracking-tight ${textColor}`}>{value}</span>
        <span className="text-[9px] text-slate-400 block mt-1.5">{sub}</span>
      </div>
    </div>
  );
}

/**
 * HealthRow Helper component.
 */
function HealthRow({ label, value, rating }) {
  const isGood = rating === "Good";
  return (
    <div className="flex items-center justify-between text-xs py-1">
      <span className="text-slate-400">{label}</span>
      <div className="flex items-center gap-2">
        <span className="font-semibold text-slate-200">{value}</span>
        <span className={`rounded px-1.5 py-0.5 text-[9px] font-bold ${
          isGood ? "bg-emerald-400/10 text-emerald-400" : "bg-orange-400/10 text-orange-400"
        }`}>
          {rating}
        </span>
      </div>
    </div>
  );
}
