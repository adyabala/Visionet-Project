export default function PromptInput({ value, onChange }) {
  return (
    <label className="block">
      <span className="mb-2 block text-xs font-medium text-slate-400">Prompt</span>
      <textarea
        value={value}
        onChange={(event) => onChange(event.target.value)}
        rows={6}
        className="min-h-36 w-full rounded-lg border border-white/10 bg-[#07111f] px-4 py-3 text-sm leading-6 text-slate-100 outline-none transition placeholder:text-slate-600 hover:border-blue-300/30 focus:border-blue-300/60"
        placeholder="Generate a DCF valuation for ABC Corp..."
      />
    </label>
  );
}
