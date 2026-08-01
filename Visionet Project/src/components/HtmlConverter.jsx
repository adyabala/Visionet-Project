import { useState, useEffect, useRef } from "react";
import axios from "axios";

// Default template HTML that demonstrates all features of the engine
const DEFAULT_HTML = `<section class="slide title-slide">
  <h1>Enterprise AI Platform</h1>
  <p class="subtitle">System Architecture & Capabilities Overview</p>
</section>

<section class="slide">
  <h2>Core AI Agent Capabilities</h2>
  <h3>Autonomous execution nodes and cognitive loops</h3>
  <ul>
    <li>Multi-agent orchestration with specialized domain knowledge</li>
    <li>Real-time financial valuation models and sensitivity grids</li>
    <li>Automated compliance screening and auditing trails</li>
    <li>Adaptive context mapping using local vector stores</li>
  </ul>
</section>

<section class="slide">
  <h2>Valuation Model Metrics</h2>
  <h3>Q2 FY2026 performance results and throughput</h3>
  <div class="stat">
    <div class="value">99.4%</div>
    <div class="label">Valuation Processing Accuracy</div>
  </div>
  <ul>
    <li>Undergo daily reinforcement calibration loops</li>
    <li>Zero-downtime ledger validation checks</li>
  </ul>
</section>

<section class="slide">
  <h2>Financial Normalization Table</h2>
  <h3>Historical normalized cash flows ($ Millions)</h3>
  <table>
    <tr>
      <th>Fiscal Year</th>
      <th>Normalized EBITDA</th>
      <th>Operating Cash Flow</th>
    </tr>
    <tr>
      <td>FY2024</td>
      <td>$45.2 M</td>
      <td>$38.7 M</td>
    </tr>
    <tr>
      <td>FY2025</td>
      <td>$52.9 M</td>
      <td>$46.1 M</td>
    </tr>
    <tr>
      <td>FY2026 (Est)</td>
      <td>$61.5 M</td>
      <td>$54.8 M</td>
    </tr>
  </table>
</section>`;

const THEMES = [
  {
    name: "Business",
    bg: "#F1F5F9",
    accent: "#4F46E5",
    text: "#1E293B",
    description: "Indigo Accent on Soft Cool White",
    colors: ["bg-slate-100", "border-indigo-600"],
  },
  {
    name: "Technology",
    bg: "#0F172A",
    accent: "#8B5CF6",
    text: "#F8FAFC",
    description: "Bright Violet on Midnight Slate",
    colors: ["bg-slate-900", "border-violet-500"],
  },
  {
    name: "Cybersecurity",
    bg: "#0B132B",
    accent: "#00E5FF",
    text: "#FFFFFF",
    description: "Electric Cyan on Deep Space Space",
    colors: ["bg-[#0b132b]", "border-cyan-400"],
  },
  {
    name: "Finance",
    bg: "#F8FAFC",
    accent: "#10B981",
    text: "#0F1E36",
    description: "Emerald Green on Navy White",
    colors: ["bg-emerald-50/50", "border-emerald-500"],
  },
];

export default function HtmlConverter() {
  const [html, setHtml] = useState(DEFAULT_HTML);
  const [theme, setTheme] = useState("Business");
  const [filename, setFilename] = useState("AI_Platform_Overview");
  const [isGeneratingPpt, setIsGeneratingPpt] = useState(false);
  const [isGeneratingPdf, setIsGeneratingPdf] = useState(false);
  const [notification, setNotification] = useState(null);
  const iframeRef = useRef(null);

  // Sync editor content with live preview iframe
  useEffect(() => {
    const activeTheme = THEMES.find((t) => t.name === theme);
    const iframe = iframeRef.current;
    if (!iframe) return;

    const doc = iframe.contentDocument || iframe.contentWindow.document;
    doc.open();
    doc.write(`
      <!DOCTYPE html>
      <html>
      <head>
        <style>
          body {
            font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            background-color: ${activeTheme.bg};
            color: ${activeTheme.text};
            margin: 0;
            padding: 24px;
            transition: all 0.3s ease;
            box-sizing: border-box;
          }
          .slide {
            border: 1px solid rgba(255, 255, 255, 0.1);
            background-color: rgba(255, 255, 255, 0.02);
            border-radius: 12px;
            padding: 32px;
            margin-bottom: 24px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
            max-width: 800px;
            margin-left: auto;
            margin-right: auto;
            position: relative;
            overflow: hidden;
          }
          .title-slide {
            border-left: 6px solid ${activeTheme.accent};
            display: flex;
            flex-direction: column;
            justify-content: center;
            min-height: 200px;
          }
          h1, h2 {
            margin-top: 0;
            font-weight: 700;
          }
          h1 {
            font-size: 2.2rem;
            color: ${activeTheme.text};
            margin-bottom: 8px;
          }
          h2 {
            font-size: 1.6rem;
            color: ${activeTheme.text};
            border-bottom: 2px solid ${activeTheme.accent}33;
            padding-bottom: 8px;
            margin-bottom: 12px;
          }
          .subtitle {
            font-size: 1.15rem;
            color: ${activeTheme.accent};
            margin-top: 0;
            font-weight: 500;
          }
          h3 {
            font-size: 1rem;
            color: ${activeTheme.accent};
            margin-top: -4px;
            margin-bottom: 16px;
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 0.05em;
          }
          ul {
            padding-left: 20px;
            margin-bottom: 0;
          }
          li {
            margin-bottom: 8px;
            font-size: 0.95rem;
            line-height: 1.5;
            opacity: 0.9;
          }
          table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 12px;
            font-size: 0.9rem;
          }
          th, td {
            border: 1px solid rgba(128, 128, 128, 0.2);
            padding: 10px 12px;
            text-align: left;
          }
          th {
            background-color: ${activeTheme.accent}20;
            font-weight: 600;
            color: ${activeTheme.accent};
          }
          tr:nth-child(even) {
            background-color: rgba(255, 255, 255, 0.015);
          }
          .stat {
            float: right;
            width: 200px;
            padding: 16px;
            background-color: rgba(255, 255, 255, 0.03);
            border: 1px solid ${activeTheme.accent}40;
            border-radius: 8px;
            text-align: center;
            margin-left: 20px;
            margin-bottom: 10px;
            box-shadow: inset 0 0 10px rgba(0,0,0,0.1);
          }
          .value {
            font-size: 2.2rem;
            font-weight: 800;
            color: ${activeTheme.accent};
            line-height: 1;
          }
          .label {
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-top: 6px;
            opacity: 0.8;
          }
        </style>
      </head>
      <body>
        ${html}
      </body>
      </html>
    `);
    doc.close();
  }, [html, theme]);

  const showToast = (message, type = "success") => {
    setNotification({ message, type });
    setTimeout(() => setNotification(null), 4000);
  };

  const handleDownload = async (format) => {
    const isPpt = format === "pptx";
    const setLoader = isPpt ? setIsGeneratingPpt : setIsGeneratingPdf;
    setLoader(true);

    try {
      const endpoint = `http://localhost:5000/api/convert/${format}`;
      const payload = {
        html,
        theme,
        filename: `${filename}.${format}`,
      };

      const response = await axios.post(endpoint, payload, {
        responseType: "blob",
      });

      // Create object URL and download file
      const blob = new Blob([response.data], {
        type: response.headers["content-type"],
      });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", `${filename}.${format}`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);

      showToast(`Successfully compiled and downloaded ${filename}.${format}!`);
    } catch (error) {
      console.error(error);
      showToast(
        `Failed to generate file. Please ensure the backend server is running on port 5000.`,
        "error"
      );
    } finally {
      setLoader(false);
    }
  };

  // Quick insertion helpers
  const insertTemplate = (type) => {
    let snippet = "";
    switch (type) {
      case "slide":
        snippet = `\n<section class="slide">
  <h2>New Slide Title</h2>
  <h3>Section overview subtitle</h3>
  <ul>
    <li>First key point detail</li>
    <li>Second analytical data point</li>
  </ul>
</section>\n`;
        break;
      case "table":
        snippet = `\n<section class="slide">
  <h2>Data Summary Table</h2>
  <table>
    <tr>
      <th>Dimension</th>
      <th>Metric Value</th>
    </tr>
    <tr>
      <td>Category A</td>
      <td>84.2%</td>
    </tr>
    <tr>
      <td>Category B</td>
      <td>91.5%</td>
    </tr>
  </table>
</section>\n`;
        break;
      case "stat":
        snippet = `\n<section class="slide">
  <h2>Metric Dashboard</h2>
  <div class="stat">
    <div class="value">14.8x</div>
    <div class="label">Efficiency Multiplier</div>
  </div>
  <ul>
    <li>Accelerated workflow pipeline throughput</li>
    <li>Decreased operational feedback delays</li>
  </ul>
</section>\n`;
        break;
      default:
        break;
    }
    setHtml((curr) => curr + snippet);
  };

  return (
    <div className="flex h-full flex-col overflow-hidden">
      {/* Top Header Actions */}
      <div className="flex flex-col gap-4 border-b border-white/10 bg-[#060c15] p-4 sm:flex-row sm:items-center sm:justify-between sm:p-5">
        <div>
          <h1 className="text-lg font-bold text-white">HTML Document Engine</h1>
          <p className="text-xs text-slate-400">
            Convert HTML markup into formatted PowerPoint presentation slides and vector PDFs.
          </p>
        </div>

        {/* Action Controls */}
        <div className="flex flex-wrap items-center gap-3">
          <div className="flex items-center gap-1.5 rounded-md border border-white/10 bg-[#07111f] px-2 py-1">
            <span className="text-[10px] uppercase font-bold text-slate-500">File Name</span>
            <input
              type="text"
              value={filename}
              onChange={(e) => setFilename(e.target.value.replace(/[^a-zA-Z0-9_-]/g, ""))}
              className="w-40 bg-transparent text-sm text-slate-200 outline-none"
              placeholder="presentation_filename"
            />
          </div>

          <button
            onClick={() => handleDownload("pptx")}
            disabled={isGeneratingPpt || isGeneratingPdf}
            className="flex h-10 items-center justify-center gap-2 rounded-md bg-blue-600 px-4 text-xs font-semibold text-white transition hover:bg-blue-500 disabled:cursor-wait disabled:bg-blue-700/50"
          >
            {isGeneratingPpt ? (
              <>
                <svg className="h-4.5 w-4.5 animate-spin text-white" viewBox="0 0 24 24" fill="none">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                </svg>
                Compiling PPTX...
              </>
            ) : (
              "Generate PPTX"
            )}
          </button>

          <button
            onClick={() => handleDownload("pdf")}
            disabled={isGeneratingPpt || isGeneratingPdf}
            className="flex h-10 items-center justify-center gap-2 rounded-md bg-emerald-600 px-4 text-xs font-semibold text-white transition hover:bg-emerald-500 disabled:cursor-wait disabled:bg-emerald-700/50"
          >
            {isGeneratingPdf ? (
              <>
                <svg className="h-4.5 w-4.5 animate-spin text-white" viewBox="0 0 24 24" fill="none">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                </svg>
                Compiling PDF...
              </>
            ) : (
              "Generate PDF"
            )}
          </button>
        </div>
      </div>

      {/* Editor & Preview Split Panel */}
      <div className="grid min-h-0 flex-1 grid-cols-1 lg:grid-cols-2">
        {/* Editor Workspace */}
        <div className="flex flex-col border-r border-white/10 bg-[#040911]">
          {/* Quick Insertion Actions & Theme Selector */}
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/5 bg-white/[0.015] px-4 py-3">
            <div className="flex items-center gap-2">
              <span className="text-xs font-medium text-slate-400">Templates:</span>
              <button
                onClick={() => insertTemplate("slide")}
                className="rounded border border-white/10 bg-white/[0.03] px-2 py-1 text-[11px] text-slate-300 transition hover:border-blue-400/50 hover:text-white"
              >
                + Add Slide
              </button>
              <button
                onClick={() => insertTemplate("table")}
                className="rounded border border-white/10 bg-white/[0.03] px-2 py-1 text-[11px] text-slate-300 transition hover:border-blue-400/50 hover:text-white"
              >
                + Add Table
              </button>
              <button
                onClick={() => insertTemplate("stat")}
                className="rounded border border-white/10 bg-white/[0.03] px-2 py-1 text-[11px] text-slate-300 transition hover:border-blue-400/50 hover:text-white"
              >
                + Add Stat Card
              </button>
            </div>

            {/* Theme Selector */}
            <div className="flex items-center gap-2">
              <span className="text-xs font-medium text-slate-400">Theme:</span>
              <select
                value={theme}
                onChange={(e) => setTheme(e.target.value)}
                className="rounded border border-white/10 bg-[#07111f] px-2.5 py-1 text-xs text-slate-300 outline-none transition focus:border-blue-500/50"
              >
                {THEMES.map((t) => (
                  <option key={t.name} value={t.name}>
                    {t.name}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {/* HTML Editor Textarea */}
          <div className="relative flex-1 p-4">
            <textarea
              value={html}
              onChange={(e) => setHtml(e.target.value)}
              className="h-full w-full resize-none rounded-lg border border-white/5 bg-[#03060c] p-4 font-mono text-sm leading-6 text-slate-300 outline-none focus:border-blue-500/30"
              placeholder="<!-- Write HTML content here -->"
            />
          </div>
        </div>

        {/* Live Preview Workspace */}
        <div className="flex flex-col bg-[#050a12] p-4 lg:p-6">
          <div className="mb-3 flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">
              Interactive Rendering Preview
            </span>
            <div className="flex items-center gap-1.5 text-xs text-slate-500">
              <span className="h-2.5 w-2.5 rounded-full bg-blue-500/30 ring-1 ring-blue-400/50" />
              Aspect Locked
            </div>
          </div>

          {/* Rendering Container Frame */}
          <div className="flex-1 overflow-hidden rounded-lg border border-white/10 bg-slate-900 shadow-2xl shadow-black/60">
            <iframe
              ref={iframeRef}
              title="Conversion Preview"
              className="h-full w-full border-0 bg-transparent"
              sandbox="allow-same-origin"
            />
          </div>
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
