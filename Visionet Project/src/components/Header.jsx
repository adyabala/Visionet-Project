export default function Header({ onSignOut }) {
  return (
    <header className="flex h-20 items-center justify-between px-4 sm:px-6">
      <div>
        <p className="text-xs font-medium uppercase tracking-[0.18em] text-blue-300/80">
          Financial Services AI Platform
        </p>
        <h1 className="mt-1 text-xl font-semibold text-white sm:text-2xl">
          Workflow Execution
        </h1>
      </div>

      <div className="hidden items-center gap-3 sm:flex">
        <div className="rounded-full border border-emerald-400/20 bg-emerald-400/10 px-3 py-1.5 text-xs font-medium text-emerald-200">
          Production Online
        </div>
        <button className="rounded-md border border-white/10 bg-white/[0.04] px-3 py-2 text-sm text-slate-200 transition hover:border-blue-300/40 hover:bg-blue-400/10">
          New workflow
        </button>
        <button
          onClick={onSignOut}
          className="rounded-md border border-white/10 bg-white/[0.04] px-3 py-2 text-sm text-slate-300 transition hover:border-red-300/30 hover:bg-red-400/10 hover:text-red-100"
        >
          Sign out
        </button>
      </div>
    </header>
  );
}
