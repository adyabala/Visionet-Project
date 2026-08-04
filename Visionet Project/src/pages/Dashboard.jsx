import { useState } from "react";

export default function Dashboard({ onTabChange, latestAnalysis }) {
  const [isAnalysisExpanded, setIsAnalysisExpanded] = useState(true);

  const portalCards = [
    {
      title: "Chat Workspace",
      description: "Ask questions, query live Yahoo Finance ticker metrics, run scenario models, and analyze business structures in a real-time conversational workflow.",
      icon: "💬",
      tab: "Chat Workspace",
      bgColor: "from-blue-600/20 to-indigo-600/5 hover:border-blue-500/50",
      btnText: "Open Chat",
    },
    {
      title: "Financial Prediction",
      description: "Upload financial statement documents (CSV/XLSX) or search public companies to project balance sheets, calculate health indices, and predict scenario metrics.",
      icon: "📈",
      tab: "Financial Prediction",
      bgColor: "from-emerald-600/20 to-teal-600/5 hover:border-emerald-500/50",
      btnText: "Run Forecast",
    },
    {
      title: "Financial Reports",
      description: "Compile and audit executive PDF research reports from targeted investment prompts utilizing ReportLab layout compilers and active orchestration agents.",
      icon: "📄",
      tab: "Financial Reports",
      bgColor: "from-violet-600/20 to-purple-600/5 hover:border-violet-500/50",
      btnText: "Generate Reports",
    },
    {
      title: "HTML Converter",
      description: "Convert slides or customized HTML layouts directly into presentation-ready PowerPoint (.pptx) decks and print-perfect vector PDF portfolios.",
      icon: "⚙️",
      tab: "HTML Converter",
      bgColor: "from-amber-600/20 to-orange-600/5 hover:border-amber-500/50",
      btnText: "Launch Converter",
    },
  ];

  return (
    <div className="flex h-full min-h-[calc(100vh-5.75rem)] flex-col overflow-y-auto p-6 space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-white tracking-tight">FinAI Intelligence Workspace</h1>
        <p className="text-sm text-slate-400 mt-2">
          Select an analysis module below to orchestrate autonomous financial workflows, run forecasts, or compile investment presentations.
        </p>
      </div>

      {/* Collapsible Latest Financial Analysis Section */}
      <div className="space-y-4">
        {latestAnalysis ? (
          <section className="rounded-xl border border-white/10 bg-white/[0.02] p-5 space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold text-white flex items-center gap-2">
                📊 Latest Financial Analysis: <span className="text-blue-400">{latestAnalysis.companyName}</span>
              </h2>
              <div className="flex items-center gap-3">
                {latestAnalysis.lastUpdated && (
                  <span className="text-[11px] text-slate-500">
                    Last Updated: {latestAnalysis.lastUpdated}
                  </span>
                )}
                <button
                  onClick={() => setIsAnalysisExpanded(!isAnalysisExpanded)}
                  className="text-xs text-slate-400 hover:text-white transition bg-white/5 px-2.5 py-1.5 rounded border border-white/10"
                >
                  {isAnalysisExpanded ? "Collapse" : "Expand"}
                </button>
              </div>
            </div>

            {isAnalysisExpanded && (
              <div className="grid grid-cols-1 md:grid-cols-3 gap-5 pt-2 animate-in fade-in duration-300">
                <div className="rounded-lg bg-white/[0.03] p-4 border border-white/5 space-y-2.5">
                  <div className="text-xs text-slate-500 font-semibold uppercase tracking-wider">Overview</div>
                  <div className="text-sm text-slate-200">
                    <span className="font-medium text-slate-400">Company:</span> {latestAnalysis.companyName}
                  </div>
                  <div className="text-sm text-slate-200">
                    <span className="font-medium text-slate-400">Forecast Period:</span> {latestAnalysis.forecastPeriod}
                  </div>
                  <div className="text-sm text-slate-200">
                    <span className="font-medium text-slate-400">Health Index:</span>{" "}
                    <span className="text-emerald-400 font-bold">{latestAnalysis.analysisResult.health.score}/100</span>
                  </div>
                  <div className="text-sm text-slate-200">
                    <span className="font-medium text-slate-400">Confidence Score:</span>{" "}
                    <span className="text-blue-300 font-semibold">{latestAnalysis.analysisResult.confidence.score}%</span>
                  </div>
                  <div className="text-sm text-slate-200 flex items-center gap-2">
                    <span className="font-medium text-slate-400">Recommendation:</span>
                    <span className={`rounded-full px-2 py-0.5 text-xs font-bold uppercase tracking-wider border ${
                      latestAnalysis.analysisResult.health.score >= 80 ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/20" :
                      latestAnalysis.analysisResult.health.score >= 60 ? "bg-blue-500/10 text-blue-400 border-blue-500/20" :
                      latestAnalysis.analysisResult.health.score >= 40 ? "bg-amber-500/10 text-amber-400 border-amber-500/20" :
                      "bg-red-500/10 text-red-400 border-red-500/20"
                    }`}>
                      {latestAnalysis.analysisResult.health.score >= 80 ? "Strong Buy" :
                       latestAnalysis.analysisResult.health.score >= 60 ? "Buy" :
                       latestAnalysis.analysisResult.health.score >= 40 ? "Hold" : "Sell"}
                    </span>
                  </div>
                </div>

                <div className="rounded-lg bg-white/[0.03] p-4 border border-white/5 space-y-2 md:col-span-2 flex flex-col justify-between">
                  <div>
                    <div className="text-xs text-slate-500 font-semibold uppercase tracking-wider">Executive Summary</div>
                    <p className="text-sm text-slate-300 leading-relaxed mt-2">
                      {latestAnalysis.analysisResult.insights.summary}
                    </p>
                  </div>
                  <div className="mt-4 flex justify-end">
                    <button
                      onClick={() => onTabChange("Financial Prediction")}
                      className="rounded-lg bg-blue-600/20 text-blue-300 border border-blue-500/30 px-3 py-1.5 text-xs font-semibold hover:bg-blue-600/30 transition"
                    >
                      View Full Prediction
                    </button>
                  </div>
                </div>

                <div className="rounded-lg bg-white/[0.03] p-4 border border-white/5 space-y-2 md:col-span-3">
                  <div className="text-xs text-slate-500 font-semibold uppercase tracking-wider mb-2">Financial Metrics (Forecasted Year)</div>
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                    <div>
                      <div className="text-xs text-slate-500">Projected Revenue</div>
                      <div className="text-sm font-semibold text-white">
                        ${latestAnalysis.analysisResult.forecast.revenue[latestAnalysis.analysisResult.forecast.revenue.length - 1].toFixed(1)}M
                      </div>
                    </div>
                    <div>
                      <div className="text-xs text-slate-500">Projected Expenses</div>
                      <div className="text-sm font-semibold text-white">
                        ${latestAnalysis.analysisResult.forecast.expenses[latestAnalysis.analysisResult.forecast.expenses.length - 1].toFixed(1)}M
                      </div>
                    </div>
                    <div>
                      <div className="text-xs text-slate-500">Projected Net Profit</div>
                      <div className="text-sm font-semibold text-white">
                        ${latestAnalysis.analysisResult.forecast.net_profit[latestAnalysis.analysisResult.forecast.net_profit.length - 1].toFixed(1)}M
                      </div>
                    </div>
                    <div>
                      <div className="text-xs text-slate-500">Net Profit Margin</div>
                      <div className="text-sm font-semibold text-emerald-400">
                        {latestAnalysis.analysisResult.health.net_margin}%
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </section>
        ) : (
          <section className="rounded-xl border border-white/5 bg-white/[0.01] p-5 text-center">
            <p className="text-sm text-slate-500">
              No recent analysis completed. Run a forecast in the{" "}
              <button
                onClick={() => onTabChange("Financial Prediction")}
                className="text-blue-400 hover:underline font-semibold"
              >
                Financial Prediction
              </button>{" "}
              workspace to see live results here.
            </p>
          </section>
        )}
      </div>

      <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
        {portalCards.map((card) => (
          <div
            key={card.title}
            className={`group relative flex flex-col justify-between rounded-xl border border-white/10 bg-gradient-to-br ${card.bgColor} p-6 transition-all duration-300 hover:-translate-y-1 hover:shadow-2xl hover:shadow-blue-500/5`}
          >
            <div>
              <div className="flex items-center gap-3 mb-4">
                <span className="text-3xl">{card.icon}</span>
                <h2 className="text-lg font-bold text-white group-hover:text-blue-100 transition-colors">
                  {card.title}
                </h2>
              </div>
              <p className="text-sm text-slate-400 leading-relaxed mb-6">
                {card.description}
              </p>
            </div>
            
            <button
              onClick={() => onTabChange && onTabChange(card.tab)}
              className="w-full rounded-lg bg-white/5 py-2.5 text-center text-sm font-semibold text-white transition hover:bg-white/10 active:scale-[0.98]"
            >
              {card.btnText}
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
