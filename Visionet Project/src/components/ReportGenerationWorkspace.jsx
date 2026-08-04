import { useState } from "react";
import api from "../services/api.js";

// Upstream agent mock datasets for report generation
const UPSTREAM_DATA = {
  metadata: {
    companyName: "Quantum Dynamics Inc.",
    reportTitle: "Q2 FY2026 Valuation & Equity Research Report",
    reportDate: "2026-06-19",
    generatedBy: "Report Generation Agent v2.5",
    modelVersion: "Gemini 1.5 Pro (Enterprise)",
    confidentialityLabel: "CONFIDENTIAL - INVESTMENT COMMITTEE ONLY",
    logoText: "QD",
  },
  executiveSummary: {
    investmentThesis: "Quantum Dynamics shows robust fundamentals driven by their new commercial quantum processor release, positioning them as an industry-leading provider. The company's expansion into enterprise SaaS contracts provides high predictability for recurring revenue over the next 10 quarters.",
    recommendation: "Strong Buy",
    targetPrice: "$185.00",
    confidenceScore: 92,
    highlights: [
      "Secured 14 new Fortune 500 multi-year contracts in Q2",
      "Gross margins improved by 240 bps due to silicon yield optimization",
      "Debt-to-equity ratio remains at a conservative 0.18",
    ]
  },
  financialMetrics: {
    kpis: [
      { metric: "Revenue ($ Millions)", fy24: "124.5", fy25: "168.2", fy26: "215.0", growth: "+27.8%" },
      { metric: "Gross Margin", fy24: "68.2%", fy25: "70.1%", fy26: "72.5%", growth: "+240 bps" },
      { metric: "EBITDA ($ Millions)", fy24: "28.4", fy25: "44.1", fy26: "62.3", growth: "+41.2%" },
      { metric: "EPS (Diluted)", fy24: "$1.12", fy25: "$1.84", fy26: "$2.65", growth: "+44.0%" },
      { metric: "Operating Margin", fy24: "18.5%", fy25: "21.2%", fy26: "24.5%", growth: "+330 bps" },
      { metric: "ROE", fy24: "14.2%", fy25: "16.8%", fy26: "19.5%", growth: "+270 bps" }
    ],
    highlights: ["Strong growth in cash flow from operations, climbing to $54.8M.", "Operating leverage expanding faster than consensus expectations."]
  },
  valuation: {
    dcfResults: "Based on a WACC of 8.4% and an exit growth rate of 2.5%, the DCF model yields a fair value of $188.50 per share, presenting an 18.2% upside from the current market price of $159.50.",
    comparableAnalysis: "Trading at 24.2x forward EV/EBITDA, representing a slight discount to peer average of 26.8x project ranges.",
    multiples: "EV/Sales: 8.8x, P/E ratio: 60.1x (Trailing), EV/EBITDA: 24.2x",
    fairValue: "$188.50",
    sensitivityAnalysis: "Sensitivity tables show that a 50 bps increase in WACC lowers fair value to $176.40, while a 50 bps reduction increases fair value to $201.20.",
    assumptions: [
      { label: "WACC (Weighted Avg Cost of Capital)", value: "8.4%" },
      { label: "Terminal Growth Rate", value: "2.5%" },
      { label: "EBITDA Exit Multiple", value: "22.0x" },
      { label: "Tax Rate", value: "21.0%" }
    ]
  },
  marketAnalysis: {
    overview: "The enterprise quantum computing industry is transitioning from experimental pilot projects to production deployments. Total Addressable Market (TAM) is expected to grow at a CAGR of 38% through 2030.",
    competitorComparison: "QD currently holds a 22.4% market share, trailing IBM (31.5%) but leading D-Wave (14.2%) and Rigetti (8.1%).",
    marketShare: "22.4%",
    trends: [
      "Adoption of hybrid quantum-classical algorithms in financial valuation modeling",
      "Supply chain bottlenecks for dilution refrigerators easing up",
      "Increased government funding under national strategic defense guidelines"
    ]
  },
  qualitativeInsights: {
    managementCommentary: "CEO Dr. Sarah Jenkins noted: 'Our manufacturing transition to the 300mm silicon process is complete, which reduces wafer costs by 40% starting next quarter.'",
    strategicDirection: "Focusing heavily on long-term SaaS subscription models rather than capital hardware sales."
  },
  riskAssessment: [
    { risk: "Silicon Fab Delays", category: "Operational", likelihood: "Medium", impact: "High", mitigation: "Dual-sourcing wafers with external fabs", source: "Risk Agent" },
    { risk: "WACC Fluctuations", category: "Market", likelihood: "Low", impact: "Medium", mitigation: "Hedging capital rates & secure long debt", source: "Valuation Agent" },
    { risk: "Patent Litigations", category: "Legal", likelihood: "Medium", impact: "High", mitigation: "Active patent filings and cross-license deals", source: "Compliance Agent" }
  ],
  aiInsights: {
    summary: "The financial reports indicate strong acceleration. However, the model highlights a critical dependency on Munich Quantum Hub uptime, which could become an operational single point of failure.",
    reasoning: "QD's transition to SaaS models creates a valuation premium. Multiples expansion is highly probable if QD maintains its coherence time leadership over the next 18 months.",
    factualObservations: "Wafer cost reduction of 40% will directly expand EBITDA margin starting next quarter. Coherence times are 1.4x peer average."
  },
  recommendations: [
    { rec: "Initiate/Increase Position", priority: "High", evidence: "DCF upside of 18.2% and robust SaaS recurring model.", impact: "Portfolio alpha expansion" },
    { rec: "Monitor Fab Utilization Rate", priority: "Medium", evidence: "Single fab bottlenecks could delay Q3 shipments.", impact: "Downside margin protection" }
  ],
  auditTrail: [
    { agent: "Executive Summary Agent", citation: "ES-102", doc: "QD_Thesis_v3.pdf", time: "2026-06-19 14:15", conf: "95%" },
    { agent: "Financial Metrics Agent", citation: "FM-304", doc: "QD_Ledger_Q2.xlsx", time: "2026-06-19 14:18", conf: "99%" },
    { agent: "Valuation Agent", citation: "VA-501", doc: "DCF_Sensitivity_QD.xlsx", time: "2026-06-19 14:22", conf: "92%" },
    { agent: "Risk Assessment Agent", citation: "RA-209", doc: "Operational_Risk_Register.pdf", time: "2026-06-19 14:29", conf: "88%" }
  ]
};

export default function ReportGenerationWorkspace() {
  const [prompt, setPrompt] = useState("Generate a comprehensive investment research report for Quantum Dynamics focusing on financial metrics, DCF valuation, and operational risks.");
  const [isCompiling, setIsCompiling] = useState(false);
  const [statusMessage, setStatusMessage] = useState("");
  const [notification, setNotification] = useState(null);

  const showToast = (message, type = "success") => {
    setNotification({ message, type });
    setTimeout(() => setNotification(null), 4500);
  };

  // Compile full HTML markup for PDF generation without any percentage CSS on table cells (which crashes ReportLab)
  const buildReportHtml = () => {
    const m = UPSTREAM_DATA.metadata;
    const es = UPSTREAM_DATA.executiveSummary;
    const fm = UPSTREAM_DATA.financialMetrics;
    const val = UPSTREAM_DATA.valuation;
    const ma = UPSTREAM_DATA.marketAnalysis;
    const qi = UPSTREAM_DATA.qualitativeInsights;
    const ai = UPSTREAM_DATA.aiInsights;

    const htmlContent = `
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8">
      <style>
        @page {
          size: letter portrait;
          margin: 1.2in 0.8in 1.0in 0.8in;
          @frame header_frame {
            -pdf-frame-content: header_content;
            left: 0.8in; width: 6.9in; top: 0.4in; height: 0.4in;
          }
          @frame footer_frame {
            -pdf-frame-content: footer_content;
            left: 0.8in; width: 6.9in; top: 10.1in; height: 0.4in;
          }
          @frame content_frame {
            left: 0.8in; width: 6.9in; top: 1.0in; height: 8.9in;
          }
        }
        
        body {
          font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
          color: #1e293b;
          background-color: #ffffff;
          font-size: 10pt;
          line-height: 1.6;
        }

        h1, h2, h3, h4 {
          color: #0f172a;
          font-weight: 700;
          margin-top: 0;
        }

        .cover-page {
          height: 100%;
          background-color: #0b1329;
          color: #ffffff;
          padding: 3in 1in 1in 1in;
          box-sizing: border-box;
        }
        .cover-logo {
          font-size: 32pt;
          font-weight: 800;
          color: #3b82f6;
          border-left: 5px solid #10b981;
          padding-left: 15px;
          margin-bottom: 40px;
        }
        .cover-title {
          font-size: 26pt;
          line-height: 1.2;
          font-weight: 800;
          color: #ffffff;
          margin-bottom: 10px;
        }
        .cover-subtitle {
          font-size: 14pt;
          color: #94a3b8;
          margin-bottom: 120px;
        }
        .cover-meta {
          border-top: 1px solid rgba(255, 255, 255, 0.1);
          padding-top: 20px;
          width: 100%;
        }
        .cover-meta td {
          border: none;
          color: #cbd5e1;
          font-size: 9pt;
          padding: 4px 0;
        }
        .cover-meta-label {
          color: #94a3b8;
          font-weight: bold;
        }
        
        h2 {
          font-size: 16pt;
          border-bottom: 1.5px solid #3b82f6;
          padding-bottom: 6px;
          margin-top: 25px;
          margin-bottom: 15px;
          -pdf-keep-with-next: true;
        }
        
        h3 {
          font-size: 12pt;
          color: #1e3a8a;
          margin-top: 15px;
          margin-bottom: 8px;
          -pdf-keep-with-next: true;
        }

        .summary-box {
          background-color: #eff6ff;
          border-left: 4px solid #3b82f6;
          padding: 15px;
          border-radius: 0 6px 6px 0;
          margin-bottom: 20px;
        }

        table {
          width: 100%;
          border-collapse: collapse;
          margin-top: 10px;
          margin-bottom: 20px;
          font-size: 9pt;
        }
        th, td {
          border: 1px solid #e2e8f0;
          padding: 8px 10px;
          text-align: left;
        }
        th {
          background-color: #f8fafc;
          font-weight: bold;
          color: #0f172a;
          border-bottom: 2px solid #cbd5e1;
        }
        tr:nth-child(even) td {
          background-color: #f8fafc;
        }

        ul {
          margin-top: 5px;
          margin-bottom: 15px;
          padding-left: 20px;
        }
        li {
          margin-bottom: 6px;
        }

        .ai-insights-box {
          background-color: #f0fdf4;
          border: 1px dashed #22c55e;
          border-radius: 6px;
          padding: 15px;
          margin: 15px 0;
        }

        .audit-tag {
          font-size: 7.5pt;
          color: #64748b;
          background-color: #f1f5f9;
          padding: 2px 5px;
          border-radius: 3px;
          font-family: monospace;
        }
      </style>
    </head>
    <body>

      <!-- Static header and footer content used by inner pages -->
      <div id="header_content" style="font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif; font-size: 7.5pt; color: #64748b; border-bottom: 0.5px solid #e2e8f0; padding-bottom: 5px;">
        ${m.companyName}  |  ${m.reportTitle}
      </div>

      <div id="footer_content" style="font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif; font-size: 7.5pt; color: #94a3b8;">
        <table style="width: 100%; border: none; margin: 0; padding: 0; background: none;">
          <tr style="background: none;">
            <td style="border: none; padding: 0;">${m.confidentialityLabel}</td>
            <td style="border: none; padding: 0; text-align: right; color: #64748b;">Page <pdf:pagenumber></td>
          </tr>
        </table>
      </div>

      <!-- COVER PAGE -->
      <div class="cover-page">
        <div class="cover-logo">${m.logoText}</div>
        <div class="cover-title">${m.companyName}</div>
        <div class="cover-title" style="font-size: 20pt; color: #10b981; font-weight: 500;">Investment Research Report</div>
        <div class="cover-subtitle">${m.reportTitle}</div>
        
        <table class="cover-meta">
          <tr>
            <td class="cover-meta-label" width="120">REPORT DATE:</td>
            <td>${m.reportDate}</td>
          </tr>
          <tr>
            <td class="cover-meta-label" width="120">GENERATED BY:</td>
            <td>${m.generatedBy}</td>
          </tr>
          <tr>
            <td class="cover-meta-label" width="120">MODEL VERSION:</td>
            <td>${m.modelVersion}</td>
          </tr>
          <tr>
            <td class="cover-meta-label" width="120">CONFIDENTIALITY:</td>
            <td>${m.confidentialityLabel}</td>
          </tr>
        </table>
      </div>

      <pdf:nextpage />

      <!-- TABLE OF CONTENTS -->
      <div>
        <h2>Table of Contents</h2>
        <table style="width: 100%; border: none; font-size: 11pt;">
          <tr style="background: none;"><td style="border: none; padding: 8px 0;">1. Executive Summary</td><td style="border: none; text-align: right; padding: 8px 0;">Page 3</td></tr>
          <tr style="background: none;"><td style="border: none; padding: 8px 0;">2. Financial Performance & Key Metrics</td><td style="border: none; text-align: right; padding: 8px 0;">Page 3</td></tr>
          <tr style="background: none;"><td style="border: none; padding: 8px 0;">3. Valuation Analysis & DCF</td><td style="border: none; text-align: right; padding: 8px 0;">Page 4</td></tr>
          <tr style="background: none;"><td style="border: none; padding: 8px 0;">4. Market & Industry Landscape</td><td style="border: none; text-align: right; padding: 8px 0;">Page 4</td></tr>
          <tr style="background: none;"><td style="border: none; padding: 8px 0;">5. Qualitative & Management Commentary</td><td style="border: none; text-align: right; padding: 8px 0;">Page 5</td></tr>
          <tr style="background: none;"><td style="border: none; padding: 8px 0;">6. Risk Matrix & Mitigations</td><td style="border: none; text-align: right; padding: 8px 0;">Page 5</td></tr>
          <tr style="background: none;"><td style="border: none; padding: 8px 0;">7. AI-Generated Insights (Audit Verified)</td><td style="border: none; text-align: right; padding: 8px 0;">Page 6</td></tr>
          <tr style="background: none;"><td style="border: none; padding: 8px 0;">8. Audit Trail & Data Lineage</td><td style="border: none; text-align: right; padding: 8px 0;">Page 6</td></tr>
        </table>
      </div>

      <pdf:nextpage />

      <!-- SECTION 1 & 2 -->
      <div>
        <h2>1. Executive Summary</h2>
        <div class="summary-box">
          <table style="width: 100%; margin: 0; background: none; border: none;">
            <tr style="background: none;">
              <td style="border: none; padding: 0;">
                <strong style="font-size: 11pt; color: #1e3a8a;">Investment Thesis Summary:</strong>
                <p style="margin-top: 5px; font-size: 9.5pt;">${es.investmentThesis}</p>
              </td>
              <td style="border: none; padding: 0 0 0 20px; vertical-align: top;" width="180">
                <div style="background-color: white; border: 1px solid #dbeafe; padding: 10px; border-radius: 5px; text-align: center;">
                  <div style="font-size: 8pt; color: #64748b; font-weight: bold; text-transform: uppercase;">Recommendation</div>
                  <div style="font-size: 16pt; font-weight: 800; color: #10b981; margin: 2px 0;">${es.recommendation}</div>
                  <div style="font-size: 8pt; color: #64748b; font-weight: bold; text-transform: uppercase; margin-top: 8px;">Target Price</div>
                  <div style="font-size: 14pt; font-weight: bold; color: #0f172a;">${es.targetPrice}</div>
                  <div style="font-size: 8.5pt; color: #3b82f6; margin-top: 5px;">Confidence Score: <strong>${es.confidenceScore}%</strong></div>
                </div>
              </td>
            </tr>
          </table>
        </div>
        
        <h3>Key Highlights</h3>
        <ul>
          ${es.highlights.map(h => `<li>${h}</li>`).join("")}
        </ul>

        <h2>2. Financial Performance & Key Metrics</h2>
        <p>Upstream financial compilation validated metrics for target periods:</p>
        <table>
          <thead>
            <tr>
              <th>Performance Indicator</th>
              <th>FY2024 (A)</th>
              <th>FY2025 (A)</th>
              <th>FY2026 (E)</th>
              <th>YoY Variance</th>
            </tr>
          </thead>
          <tbody>
            ${fm.kpis.map(k => `
              <tr>
                <td><strong>${k.metric}</strong></td>
                <td>${k.fy24 || "Not Available"}</td>
                <td>${k.fy25 || "Not Available"}</td>
                <td>${k.fy26 || "Not Available"}</td>
                <td style="color: #10b981; font-weight: bold;">${k.growth}</td>
              </tr>
            `).join("")}
          </tbody>
        </table>
        
        <ul>
          ${fm.highlights.map(h => `<li>${h}</li>`).join("")}
        </ul>
      </div>

      <pdf:nextpage />

      <!-- SECTION 3 & 4 -->
      <div>
        <h2>3. Valuation Analysis</h2>
        <h3>Discounted Cash Flow (DCF) Results</h3>
        <p>${val.dcfResults}</p>
        
        <h3>Comparable Peer Multiples</h3>
        <p>${val.comparableAnalysis}</p>
        
        <table style="width: 70%; margin: 15px 0;">
          <thead>
            <tr>
              <th>Valuation Multiple</th>
              <th>Calculated Metric</th>
            </tr>
          </thead>
          <tbody>
            <tr><td>EV / EBITDA (Forward)</td><td><strong>24.2x</strong></td></tr>
            <tr><td>EV / Sales</td><td><strong>8.8x</strong></td></tr>
            <tr><td>Target Implied P/E</td><td><strong>60.1x</strong></td></tr>
            <tr><td>Implied Fair Value Share Price</td><td><strong style="color: #10b981; font-size: 11pt;">${val.fairValue}</strong></td></tr>
          </tbody>
        </table>

        <h3>Valuation Model Sensitivity Assumptions</h3>
        <p>${val.sensitivityAnalysis}</p>
        
        <table>
          <thead>
            <tr>
              <th>Key Model Assumption Parameter</th>
              <th>Assumed Value</th>
            </tr>
          </thead>
          <tbody>
            ${val.assumptions.map(a => `
              <tr>
                <td>${a.label}</td>
                <td><strong>${a.value}</strong></td>
              </tr>
            `).join("")}
          </tbody>
        </table>

        <h2>4. Market & Industry Landscape</h2>
        <p>${ma.overview}</p>

        <h3>Competitor Landscapes & Market Share</h3>
        <p><strong>QD Market Share:</strong> ${ma.marketShare} vs Peer averages. Coherence ratio benchmarked at 1.4x standard limits.</p>
        
        <table style="width: 60%; margin: 10px 0;">
          <thead>
            <tr><th>Competitor Brand</th><th>Estimated Market Share</th></tr>
          </thead>
          <tbody>
            <tr><td>IBM Corp</td><td>31.5%</td></tr>
            <tr><td><strong>Quantum Dynamics (QD)</strong></td><td><strong>22.4%</strong></td></tr>
            <tr><td>D-Wave Systems</td><td>14.2%</td></tr>
            <tr><td>Rigetti Computing</td><td>8.1%</td></tr>
          </tbody>
        </table>
      </div>

      <pdf:nextpage />

      <!-- SECTION 5 & 6 -->
      <div>
        <h2>5. Qualitative Insights & Management Commentary</h2>
        <h3>Earnings Calls Summary</h3>
        <p>Earnings call updates validated focus areas.</p>
        
        <h3>Management Strategic Direction</h3>
        <div style="background-color: #f8fafc; border-left: 3px solid #cbd5e1; padding: 10px; font-style: italic; margin-bottom: 20px;">
          "${qi.managementCommentary}"
        </div>
        <p>${qi.strategicDirection}</p>

        <h2>6. Risk Assessment Matrix</h2>
        <p>The Risk Assessment Agent validated the following risk profiles and active mitigation procedures:</p>
        
        <table>
          <thead>
            <tr>
              <th>Identified Risk</th>
              <th>Category</th>
              <th>Likelihood</th>
              <th>Impact</th>
              <th>Mitigation Action Plan</th>
            </tr>
          </thead>
          <tbody>
            ${UPSTREAM_DATA.riskAssessment.map(r => `
              <tr>
                <td><strong>${r.risk}</strong></td>
                <td>${r.category}</td>
                <td style="color: #f59e0b; font-weight: bold;">${r.likelihood}</td>
                <td style="color: #ef4444; font-weight: bold;">${r.impact}</td>
                <td>${r.mitigation}</td>
              </tr>
            `).join("")}
          </tbody>
        </table>
      </div>

      <pdf:nextpage />

      <!-- SECTION 7 & 8 -->
      <div>
        <h2>7. AI Generated Insights</h2>
        <div class="ai-insights-box">
          <strong style="color: #15803d; font-size: 11pt;">System Reasoning Summary:</strong>
          <p style="margin-top: 5px; font-size: 9.5pt;">${ai.summary}</p>
          <hr style="border: none; border-top: 1px dashed #bbf7d0; margin: 10px 0;">
          <p><strong>Underlying Reasoning Model:</strong> ${ai.reasoning}</p>
          <p><strong>Factual Observations Root:</strong> ${ai.factualObservations}</p>
        </div>

        <h3>Recommendations Matrix</h3>
        <table>
          <thead>
            <tr>
              <th>Actionable Recommendation</th>
              <th>Priority</th>
              <th>Evidence Base</th>
              <th>Expected Portfolio Impact</th>
            </tr>
          </thead>
          <tbody>
            ${UPSTREAM_DATA.recommendations.map(r => `
              <tr>
                <td><strong>${r.rec}</strong></td>
                <td>
                  <span style="background-color: ${r.priority === "High" ? "#fef2f2" : "#fffbeb"}; 
                               color: ${r.priority === "High" ? "#ef4444" : "#d97706"}; 
                               padding: 2px 6px; border-radius: 4px; font-size: 8pt; font-weight: bold;">
                    ${r.priority}
                  </span>
                </td>
                <td>${r.evidence}</td>
                <td>${r.impact}</td>
              </tr>
            `).join("")}
          </tbody>
        </table>

        <h2>8. Audit Trail & Data Lineage</h2>
        <p>Traceability matrix linking report content back to source upstream models:</p>
        
        <table>
          <thead>
            <tr>
              <th>Source Agent</th>
              <th>Citation Key</th>
              <th>Verification Document</th>
              <th>Timestamp</th>
              <th>Agent Confidence</th>
            </tr>
          </thead>
          <tbody>
            ${UPSTREAM_DATA.auditTrail.map(a => `
              <tr>
                <td><strong>${a.agent}</strong></td>
                <td><span class="audit-tag">${a.citation}</span></td>
                <td>${a.doc}</td>
                <td>${a.time}</td>
                <td style="font-weight: bold; color: #3b82f6;">${a.conf}</td>
              </tr>
            `).join("")}
          </tbody>
        </table>
      </div>

    </body>
    </html>
    `;
    return htmlContent;
  };

  // Compile and trigger PDF generation
  const handleGenerateReport = async () => {
    if (!prompt.trim()) {
      showToast("Please enter a compilation prompt", "error");
      return;
    }
    
    setIsCompiling(true);
    setStatusMessage("Agent parsing input prompt...");

    try {
      await new Promise(r => setTimeout(r, 600));
      setStatusMessage("Orchestrating financial analysis agents...");
      
      await new Promise(r => setTimeout(r, 800));
      setStatusMessage("Generating report metadata & forecasting models...");

      await new Promise(r => setTimeout(r, 600));
      setStatusMessage("Compiling PDF layout structures...");
      
      const filename = "Financial_Report.pdf";
      const endpoint = "http://localhost:5000/api/report/generate";
      
      const response = await api.post("/api/report/generate", {
        prompt: prompt.trim(),
        filename
      }, {
        responseType: "blob"
      });

      const blob = new Blob([response.data], { type: "application/pdf" });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", filename);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
      
      showToast("Financial_Report.pdf compiled and downloaded!");
    } catch (err) {
      console.error(err);
      const serverErrorMsg = "Failed to compile report. Make sure your Python Flask backend is running on port 5000.";
      showToast(serverErrorMsg, "error");
    } finally {
      setIsCompiling(false);
      setStatusMessage("");
    }
  };

  return (
    <div className="flex h-full min-h-[calc(100vh-6rem)] items-center justify-center p-4 sm:p-6 bg-[#040814]/40">
      
      <div className="w-full max-w-2xl rounded-xl border border-white/10 bg-[#060c18]/90 p-6 sm:p-8 shadow-2xl backdrop-blur-md">
        
        {/* Header */}
        <div className="mb-6 text-center">
          <div className="mx-auto mb-3 grid h-12 w-12 place-items-center rounded-lg bg-emerald-500/10 text-xl font-bold text-emerald-400 border border-emerald-500/20 shadow-[0_0_15px_rgba(52,211,153,0.15)]">
            RG
          </div>
          <h1 className="text-xl font-bold text-white tracking-wide">Financial Report Generation Agent</h1>
          <p className="mt-1.5 text-xs text-slate-400">
            Transform upstream AI outputs into a professionally formatted PDF.
          </p>
        </div>

        {/* Input Prompts */}
        <div className="space-y-4">
          <label className="block">
            <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400">Report Prompt / Guidelines</span>
            <textarea
              rows={5}
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              placeholder="Provide instructions or focus areas for the compiler agent..."
              disabled={isCompiling}
              className="mt-2 w-full rounded-lg border border-white/10 bg-[#07111f] p-3 text-xs leading-relaxed text-slate-200 outline-none transition focus:border-emerald-500/40 focus:ring-1 focus:ring-emerald-500/20 resize-none placeholder:text-slate-600 disabled:opacity-50"
            />
          </label>

          {/* Action button */}
          <button
            onClick={handleGenerateReport}
            disabled={isCompiling}
            className="w-full flex h-11 items-center justify-center gap-2 rounded-lg bg-emerald-600 font-semibold text-xs text-white transition hover:bg-emerald-500 hover:scale-[1.01] active:scale-[0.99] disabled:opacity-50 disabled:cursor-wait disabled:scale-100 shadow-lg shadow-emerald-950/40"
          >
            {isCompiling ? (
              <>
                <svg className="h-4 w-4 animate-spin text-white" viewBox="0 0 24 24" fill="none">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                </svg>
                Compiling Report...
              </>
            ) : (
              "Generate Report as PDF"
            )}
          </button>

          {/* Status Message */}
          {isCompiling && (
            <div className="text-center py-2 flex items-center justify-center gap-2">
              <span className="inline-block h-2 w-2 rounded-full bg-emerald-400 animate-ping" />
              <span className="text-[11px] font-medium text-slate-400 italic">{statusMessage}</span>
            </div>
          )}
        </div>

      </div>

      {/* Toast Notification */}
      {notification && (
        <div
          className={`fixed bottom-5 right-5 z-50 flex items-center gap-3 rounded-lg border px-4 py-3 shadow-lg transition-all duration-300 ${
            notification.type === "error"
              ? "border-red-500/20 bg-red-950/80 text-red-200"
              : "border-emerald-500/20 bg-emerald-950/80 text-emerald-200"
          }`}
        >
          <span className="text-sm">{notification.message}</span>
        </div>
      )}
    </div>
  );
}
