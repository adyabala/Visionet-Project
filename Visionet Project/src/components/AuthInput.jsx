export default function AuthInput({ label, type = "text", value, onChange, placeholder }) {
  return (
    <label className="block">
      <span className="mb-2 block text-xs font-medium text-slate-400">{label}</span>
      <input
        type={type}
        value={value}
        onChange={(event) => onChange(event.target.value)}
        placeholder={placeholder}
        className="h-11 w-full rounded-md border border-white/10 bg-[#07111f] px-3 text-sm text-slate-100 outline-none transition placeholder:text-slate-600 hover:border-blue-300/30 focus:border-blue-300/60"
      />
    </label>
  );
}
