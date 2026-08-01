export default function AuthLayout({ children, eyebrow, title, subtitle }) {
  return (
    <main className="grid min-h-screen grid-cols-1 bg-[#05070d] text-slate-100 lg:grid-cols-[minmax(0,0.92fr)_minmax(28rem,1fr)]">
      <section className="hidden border-r border-white/10 bg-[#050a13] p-10 lg:flex lg:flex-col">
        <div className="flex items-center gap-3">
          <div className="grid h-11 w-11 place-items-center rounded-lg bg-blue-500/15 text-sm font-bold text-blue-100 ring-1 ring-blue-300/25">
            FA
          </div>
          <div>
            <div className="text-base font-semibold text-white">FinAI Platform</div>
            <div className="text-xs text-slate-500">Financial Services AI Workflow OS</div>
          </div>
        </div>

        <div className="mt-auto max-w-md">
          <p className="text-xs font-medium uppercase tracking-[0.18em] text-blue-300/80">
            Enterprise Intelligence
          </p>
          <h1 className="mt-4 text-4xl font-semibold leading-tight text-white">
            Secure AI workflows for valuation, research, compliance, and reporting.
          </h1>
          <p className="mt-5 text-sm leading-6 text-slate-400">
            Coordinate financial agents, source documents, human approvals, and generated
            outputs from one controlled operating layer.
          </p>

          <div className="mt-8 grid grid-cols-3 gap-3">
            {["SOC2-ready", "MCP synced", "Low latency"].map((item) => (
              <div key={item} className="rounded-lg border border-white/10 bg-white/[0.035] p-3">
                <div className="h-1.5 w-1.5 rounded-full bg-emerald-300" />
                <div className="mt-3 text-xs text-slate-300">{item}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="flex min-h-screen items-center justify-center px-4 py-8 sm:px-6">
        <div className="w-full max-w-md">
          <div className="mb-8 lg:hidden">
            <div className="flex items-center gap-3">
              <div className="grid h-10 w-10 place-items-center rounded-lg bg-blue-500/15 text-sm font-bold text-blue-100 ring-1 ring-blue-300/25">
                FA
              </div>
              <div>
                <div className="font-semibold text-white">FinAI Platform</div>
                <div className="text-xs text-slate-500">Enterprise Workflow OS</div>
              </div>
            </div>
          </div>

          <div className="mb-6">
            <p className="text-xs font-medium uppercase tracking-[0.18em] text-blue-300/80">
              {eyebrow}
            </p>
            <h2 className="mt-3 text-3xl font-semibold text-white">{title}</h2>
            <p className="mt-2 text-sm leading-6 text-slate-400">{subtitle}</p>
          </div>

          <div className="rounded-lg border border-white/10 bg-white/[0.045] p-5 shadow-2xl shadow-black/20 sm:p-6">
            {children}
          </div>
        </div>
      </section>
    </main>
  );
}
