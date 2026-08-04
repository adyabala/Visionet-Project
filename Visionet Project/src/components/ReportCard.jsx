export default function ReportCard({ title, type, status, compact = false, showDownload = false, onDownload }) {
  return (
    <section className={`${compact ? "border-t border-white/10 pt-4" : ""}`}>
      {compact && <h2 className="mb-3 text-sm font-semibold text-white">Recent Output</h2>}
      <div className="rounded-lg border border-white/10 bg-white/[0.04] p-4">
        <div className="flex items-start justify-between gap-3">
          <div className="min-w-0">
            <div className="truncate text-sm font-semibold text-white">{title}</div>
            <div className="mt-1 text-xs text-slate-500">{type}</div>
          </div>
          <span className="rounded-full bg-emerald-400/10 px-2 py-1 text-xs text-emerald-200">
            {status}
          </span>
        </div>

        {showDownload && (
          <button 
            onClick={onDownload}
            className="mt-4 rounded-md border border-blue-300/25 bg-blue-400/10 px-3 py-2 text-sm font-medium text-blue-100 transition hover:border-blue-300/50 hover:bg-blue-400/15"
          >
            Download report
          </button>
        )}
      </div>
    </section>
  );
}
