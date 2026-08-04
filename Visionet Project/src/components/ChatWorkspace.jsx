import { useState, useEffect, useRef } from "react";
import MessageBubble from "./MessageBubble.jsx";
import ReportCard from "./ReportCard.jsx";
import api, { API_BASE_URL } from "../services/api.js";

// Helper to resolve/create persistent session ID
const getSessionId = () => {
  let id = sessionStorage.getItem("visionet_chat_session_id");
  if (!id) {
    id = "session_" + Math.random().toString(36).substring(2, 11) + "_" + Date.now();
    sessionStorage.setItem("visionet_chat_session_id", id);
  }
  return id;
};

const initialMessages = [
  {
    id: 1,
    sender: "agent",
    text: "Hello! I am your real-time financial intelligence assistant. Ask me anything about live company data, uploaded financial statement documents, forecast pipelines, or stored reports. You can also upload a statement to begin an analysis.",
    updates: []
  }
];

const quickActions = [
  "NexaFlow H1 Performance",
  "Nvidia stock price",
  "Run forecast for Nvidia",
  "Explain my uploaded statement",
];

export default function ChatWorkspace() {
  const sessionId = getSessionId();

  // Load messages from sessionStorage if available, otherwise use initialMessages
  const [messages, setMessages] = useState(() => {
    const saved = sessionStorage.getItem("visionet_chat_messages");
    return saved ? JSON.parse(saved) : initialMessages;
  });
  
  const [draft, setDraft] = useState("");
  const [attachedFile, setAttachedFile] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [isStreaming, setIsStreaming] = useState(false);
  const [activeTool, setActiveTool] = useState(null);
  const [latestReport, setLatestReport] = useState(null);

  const fileInputRef = useRef(null);
  const messagesEndRef = useRef(null);

  // Scroll to bottom and persist messages on change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    sessionStorage.setItem("visionet_chat_messages", JSON.stringify(messages));
  }, [messages]);

  const handleAttachClick = () => {
    fileInputRef.current?.click();
  };

  const handleFileSelect = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    // Client-side validation
    const allowed = ["csv", "xlsx", "pdf"];
    const ext = file.name.split(".").pop().toLowerCase();
    if (!allowed.includes(ext)) {
      alert("Unsupported file format. Please upload CSV, XLSX, or PDF.");
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      alert("File exceeds maximum size limit of 10MB.");
      return;
    }

    setIsUploading(true);
    const formData = new FormData();
    formData.append("file", file);
    formData.append("session_id", sessionId);

    try {
      const res = await api.post("/api/chat/upload", formData, {
        headers: { "Content-Type": "multipart/form-data" }
      });
      setAttachedFile(file.name);
      
      // Notify session
      setMessages(prev => [
        ...prev,
        {
          id: Date.now(),
          sender: "agent",
          text: `📎 Statement uploaded successfully: **${file.name}**. I've parsed its historical metrics and they are ready for analysis or forecasting!`,
          updates: ["Normalizing ledger...", "Historical metrics mapped."]
        }
      ]);
    } catch (err) {
      console.error(err);
      alert(err.response?.data?.error || "Failed to upload and parse statement file.");
    } finally {
      setIsUploading(false);
      e.target.value = null; // reset file input
    }
  };

  const sendMessage = async (overrideText) => {
    const textToSend = typeof overrideText === "string" ? overrideText : draft;
    if (!textToSend.trim() && !attachedFile) return;

    const userMsgId = Date.now();
    const userMsg = {
      id: userMsgId,
      sender: "user",
      text: textToSend.trim(),
      attachment: attachedFile || undefined
    };

    const agentMsgId = Date.now() + 1;
    const initialAgentMsg = {
      id: agentMsgId,
      sender: "agent",
      text: "",
      updates: []
    };

    setMessages(prev => [...prev, userMsg, initialAgentMsg]);
    setDraft("");
    setAttachedFile(null);
    setIsStreaming(true);

    try {
      const response = await fetch(`${API_BASE_URL}/api/chat/stream`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          prompt: textToSend.trim(),
          session_id: sessionId
        })
      });

      if (!response.ok) {
        throw new Error("Failed to connect to assistant stream.");
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder("utf-8");
      let buffer = "";

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n");
        buffer = lines.pop(); // Hold onto partial line

        for (const line of lines) {
          const cleanLine = line.trim();
          if (cleanLine.startsWith("data: ")) {
            const dataStr = cleanLine.substring(6).trim();
            if (dataStr) {
              try {
                const parsed = jsonParseSafe(dataStr);
                if (!parsed) continue;

                if (parsed.event === "token") {
                  setMessages(prev => prev.map(m => {
                    if (m.id === agentMsgId) {
                      return { ...m, text: m.text + parsed.text };
                    }
                    return m;
                  }));
                } else if (parsed.event === "tool_start") {
                  setActiveTool(parsed.tool_name);
                  setMessages(prev => prev.map(m => {
                    if (m.id === agentMsgId) {
                      const toolLabel = `Using tool: ${formatToolName(parsed.tool_name)}`;
                      return {
                        ...m,
                        updates: [...(m.updates || []), toolLabel]
                      };
                    }
                    return m;
                  }));
                } else if (parsed.event === "tool_end") {
                  setActiveTool(null);
                  
                  // If tool execution output indicates forecast generation
                  if (parsed.tool_name === "get_forecast_results" && parsed.result && !parsed.result.error) {
                    const src = parsed.result.source || "Company";
                    setLatestReport({
                      title: `${src.replace(/\.[^/.]+$/, "")}_Forecast_Summary`,
                      type: "AI Forecasting Results",
                      status: "Ready",
                      data: parsed.result
                    });
                  }
                } else if (parsed.event === "error") {
                  setMessages(prev => prev.map(m => {
                    if (m.id === agentMsgId) {
                      return { ...m, text: m.text + `\n\n*(Error: ${parsed.message})*` };
                    }
                    return m;
                  }));
                }
              } catch (e) {
                console.error("Stream parse error", e);
              }
            }
          }
        }
      }
    } catch (err) {
      console.error(err);
      setMessages(prev => prev.map(m => {
        if (m.id === agentMsgId) {
          return { ...m, text: m.text + "\n\n*(Connection error: Failed to retrieve response from assistant server.)*" };
        }
        return m;
      }));
    } finally {
      setIsStreaming(false);
      setActiveTool(null);
    }
  };

  const jsonParseSafe = (str) => {
    try {
      return JSON.parse(str);
    } catch (e) {
      return null;
    }
  };

  const formatToolName = (name) => {
    return name
      .replace("get_live_company_data", "Yahoo Finance Search")
      .replace("get_uploaded_statement_data", "Uploaded Statement Store")
      .replace("get_forecast_results", "8-Step Prediction Pipeline")
      .replace("search_reports", "Stored Reports Database");
  };

  const clearSession = () => {
    if (window.confirm("Are you sure you want to clear the conversation history?")) {
      sessionStorage.removeItem("visionet_chat_messages");
      setMessages(initialMessages);
      setLatestReport(null);
    }
  };

  const handleDownloadReport = async () => {
    if (!latestReport || !latestReport.data) return;
    try {
      const data = latestReport.data;
      const historicalData = data.historical_data;
      const analysisResult = data;
      const companyName = data.source || "Forecast Summary";

      const finalRev = analysisResult.forecast.revenue[analysisResult.forecast.revenue.length - 1];
      const finalExp = analysisResult.forecast.expenses[analysisResult.forecast.expenses.length - 1];
      const finalProfit = analysisResult.forecast.net_profit[analysisResult.forecast.net_profit.length - 1];
      const finalCf = analysisResult.forecast.cash_flow[analysisResult.forecast.cash_flow.length - 1];
      
      const payload = {
        filename: `${companyName.replace(/\s+/g, "_")}_Forecast.pdf`,
        data: {
          metadata: {
            companyName: companyName,
            reportTitle: "Financial Projection & Analysis",
            reportDate: new Date().toISOString().split("T")[0],
            generatedBy: "FinAI Forecasting Agent v1.0",
            modelVersion: "Gemini 1.5 Pro (Forecasting Engine)",
            confidentialityLabel: "CONFIDENTIAL",
            logoText: companyName.split(" ").map(w => w[0]).join("").slice(0, 3).toUpperCase()
          },
          executiveSummary: {
            investmentThesis: analysisResult.insights.summary,
            recommendation: `Forecast Health: ${analysisResult.health.status}`,
            targetPrice: `Health Score: ${analysisResult.health.score}/100`,
            confidenceScore: analysisResult.confidence.score,
            highlights: [
              `Projected revenue reaches $${finalRev.toFixed(1)}M under core trend parameters.`,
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
              { label: "Prediction Period", value: "1 Year" },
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
    } catch (err) {
      console.error(err);
      alert("Failed to download PDF report.");
    }
  };

  return (
    <section className="mt-4 flex min-h-[38rem] flex-col rounded-lg border border-white/10 bg-[#050b14]/72">
      <div className="border-b border-white/10 px-4 py-4 sm:px-5">
        <div className="flex flex-col gap-1 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h2 className="text-base font-semibold text-white">AI Workflow Workspace</h2>
            <p className="text-sm text-slate-500">Live conversation, workflow state, and generated outputs.</p>
          </div>
          <div className="flex items-center gap-3">
            <button 
              onClick={clearSession}
              className="rounded border border-white/10 bg-white/[0.02] px-2.5 py-1 text-xs font-medium text-slate-400 transition hover:bg-white/[0.05] hover:text-white"
            >
              Clear History
            </button>
            <span className="w-fit rounded-full border border-blue-300/20 bg-blue-400/10 px-3 py-1 text-xs text-blue-200">
              {isStreaming ? "Analyst streaming..." : "Ready"}
            </span>
          </div>
        </div>
      </div>

      <div className="flex-1 space-y-5 overflow-y-auto p-4 sm:p-5 max-h-[28rem]">
        {messages.map((message) => (
          <MessageBubble key={message.id} message={message} />
        ))}
        
        {/* Dynamic Tool active spinner */}
        {activeTool && (
          <div className="flex items-center gap-2 text-xs text-blue-400 animate-pulse px-4 py-2 bg-blue-500/[0.02] border border-blue-400/10 rounded-lg w-fit">
            <svg className="h-3 w-3 animate-spin text-blue-400" viewBox="0 0 24 24" fill="none">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
            </svg>
            <span>Invoking {formatToolName(activeTool)}...</span>
          </div>
        )}

        {/* Dynamic recent output ReportCard */}
        {latestReport && (
          <div className="max-w-xl animate-in fade-in slide-in-from-bottom-2 duration-300">
            <ReportCard
              title={latestReport.title}
              type={latestReport.type}
              status={latestReport.status}
              showDownload={true}
              onDownload={handleDownloadReport}
            />
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      <div className="border-t border-white/10 p-4 sm:p-5">
        <div className="mb-3 flex flex-wrap gap-2">
          {quickActions.map((action) => (
            <button
              key={action}
              disabled={isStreaming}
              onClick={() => sendMessage(action)}
              className="rounded-full border border-white/10 bg-white/[0.035] px-3 py-1.5 text-xs text-slate-300 transition hover:border-blue-300/35 hover:text-blue-100 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {action}
            </button>
          ))}
        </div>

        {/* Upload attachments status and input container */}
        <div className="space-y-2">
          {attachedFile && (
            <div className="flex items-center gap-2 rounded-md bg-emerald-500/10 border border-emerald-400/20 px-3 py-1.5 text-xs text-emerald-200 w-fit">
              <span>📎 Attached: {attachedFile}</span>
              <button 
                onClick={() => setAttachedFile(null)} 
                className="text-slate-400 hover:text-white font-bold text-sm ml-1.5"
              >
                ×
              </button>
            </div>
          )}

          {isUploading && (
            <div className="flex items-center gap-2 text-xs text-slate-400 animate-pulse">
              <svg className="h-3.5 w-3.5 animate-spin text-slate-400" viewBox="0 0 24 24" fill="none">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
              </svg>
              <span>Uploading & Parsing file statement...</span>
            </div>
          )}

          <div className="flex items-end gap-2 rounded-lg border border-white/10 bg-[#07111f] p-2">
            <input 
              type="file"
              ref={fileInputRef}
              onChange={handleFileSelect}
              style={{ display: "none" }}
              accept=".csv,.xlsx,.pdf"
            />
            <button 
              disabled={isStreaming || isUploading}
              onClick={handleAttachClick}
              className="h-10 rounded-md border border-white/10 px-3 text-sm text-slate-300 transition hover:border-blue-300/40 hover:text-blue-100 disabled:opacity-50"
            >
              Attach
            </button>
            <textarea
              value={draft}
              disabled={isStreaming}
              onChange={(event) => setDraft(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Enter" && !event.shiftKey) {
                  event.preventDefault();
                  sendMessage();
                }
              }}
              rows={1}
              className="max-h-32 min-h-10 flex-1 bg-transparent px-2 py-2 text-sm text-slate-100 outline-none placeholder:text-slate-600 resize-none disabled:opacity-50"
              placeholder="Ask the agent to query live stock profiles, parse uploaded statement data, or run forecast forecasts..."
            />
            <button
              onClick={() => sendMessage()}
              disabled={isStreaming || (!draft.trim() && !attachedFile)}
              className="h-10 rounded-md bg-blue-500 px-4 text-sm font-semibold text-white transition hover:bg-blue-400 disabled:bg-slate-800 disabled:text-slate-500 disabled:cursor-not-allowed"
            >
              Send
            </button>
          </div>
        </div>
      </div>
    </section>
  );
}

