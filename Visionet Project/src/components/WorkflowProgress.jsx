export default function WorkflowProgress({ steps }) {
  return (
    <section>
      <h2 className="text-sm font-semibold text-white">Workflow Progress</h2>
      <div className="mt-4 space-y-4">
        {steps.map((step, index) => (
          <div key={step.label} className="flex gap-3">
            <div className="flex flex-col items-center">
              <span
                className={`h-3 w-3 rounded-full ${
                  step.status === "complete"
                    ? "bg-emerald-300"
                    : step.status === "active"
                      ? "bg-blue-300 shadow-[0_0_14px_rgba(147,197,253,0.5)]"
                      : "bg-slate-700"
                }`}
              />
              {index < steps.length - 1 && <span className="mt-2 h-8 w-px bg-white/10" />}
            </div>
            <div className="-mt-1">
              <div className="text-sm text-slate-200">{step.label}</div>
              <div className="text-xs capitalize text-slate-500">{step.status}</div>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
