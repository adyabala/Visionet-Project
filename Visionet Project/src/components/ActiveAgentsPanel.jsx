export default function ActiveAgentsPanel({ agents }) {
  return (
    <section className="border-t border-white/10 pt-4">
      <h2 className="text-sm font-semibold text-white">Active Agents</h2>
      <div className="mt-3 space-y-2">
        {agents.map((agent) => (
          <div key={agent.name} className="flex items-center justify-between rounded-md bg-white/[0.03] px-3 py-2">
            <span className="text-sm text-slate-300">{agent.name}</span>
            <span
              className={`h-2 w-2 rounded-full ${
                agent.status === "active" ? "bg-emerald-300" : "bg-slate-600"
              }`}
              aria-label={agent.status}
            />
          </div>
        ))}
      </div>
    </section>
  );
}
