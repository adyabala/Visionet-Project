const navItems = [
  "Dashboard",
  "Financial Prediction",
  "HTML Converter",
  "Workflow Execution",
  "AI Agents",
  "Financial Reports",
  "Approvals",
  "Monitoring",
  "Knowledge Base",
  "Logs & Audit",
  "Settings",
];

export default function Sidebar({ activeTab, onTabChange }) {
  return (
    <aside className="hidden w-64 shrink-0 border-r border-white/10 bg-[#050a13]/92 px-3 py-4 md:flex md:flex-col">
      <div className="mb-7 flex items-center gap-3 px-2">
        <div className="grid h-9 w-9 place-items-center rounded-lg bg-blue-500/15 text-sm font-bold text-blue-200 ring-1 ring-blue-300/25">
          FA
        </div>
        <div>
          <div className="text-sm font-semibold text-white">FinAI Platform</div>
          <div className="text-xs text-slate-500">Enterprise Workflow OS</div>
        </div>
      </div>

      <nav className="space-y-1">
        {navItems.map((item) => {
          const isActive = item === activeTab;
          return (
            <button
              key={item}
              onClick={() => onTabChange && onTabChange(item)}
              className={`w-full rounded-md px-3 py-2.5 text-left text-sm transition ${
                isActive
                  ? "bg-blue-500/12 text-blue-100 ring-1 ring-blue-300/15"
                  : "text-slate-400 hover:bg-white/[0.04] hover:text-slate-100"
              }`}
            >
              {item}
            </button>
          );
        })}
      </nav>

      <div className="mt-auto rounded-lg border border-white/10 bg-white/[0.035] p-3">
        <div className="mb-3 flex items-center justify-between">
          <span className="text-xs font-semibold text-slate-200">System Health</span>
          <span className="h-2 w-2 rounded-full bg-emerald-400 shadow-[0_0_12px_rgba(52,211,153,0.55)]" />
        </div>
        <StatusRow label="API status" value="Online" tone="text-emerald-300" />
        <StatusRow label="MCP connector" value="Synced" tone="text-blue-300" />
        <StatusRow label="Response time" value="214 ms" tone="text-slate-300" />
      </div>
    </aside>
  );
}

function StatusRow({ label, value, tone }) {
  return (
    <div className="flex items-center justify-between py-1.5 text-xs">
      <span className="text-slate-500">{label}</span>
      <span className={tone}>{value}</span>
    </div>
  );
}
