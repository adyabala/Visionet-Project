import { useState } from "react";
import FileUpload from "./FileUpload.jsx";
import PromptInput from "./PromptInput.jsx";

const fields = [
  {
    label: "Workflow Type",
    key: "workflowType",
    options: ["Valuation Analysis", "Equity Research", "KYC Analysis", "Fund Administration"],
  },
  {
    label: "Agent Selection",
    key: "agent",
    options: ["Valuation Agent", "Research Agent", "Compliance Agent", "Report Generation Agent"],
  },
  {
    label: "Priority",
    key: "priority",
    options: ["Low", "Medium", "High"],
  },
  {
    label: "Output Format",
    key: "outputFormat",
    options: ["PDF", "Excel", "PowerPoint"],
  },
];

export default function WorkflowConfigPanel({ onTabChange }) {
  const [form, setForm] = useState({
    workflowType: "Valuation Analysis",
    agent: "Valuation Agent",
    priority: "Medium",
    outputFormat: "PDF",
    prompt: "Generate a DCF valuation for ABC Corp using the uploaded financial statements.",
    files: [],
  });
  const [isStarting, setIsStarting] = useState(false);

  const updateField = (key, value) => setForm((current) => ({ ...current, [key]: value }));

  const handleStart = async () => {
    setIsStarting(true);
    // Simulating workflow starting logic in-component
    await new Promise((resolve) => window.setTimeout(resolve, 550));
    setIsStarting(false);
    if (form.agent === "Report Generation Agent" && onTabChange) {
      onTabChange("Financial Reports");
    }
  };

  return (
    <section className="rounded-lg border border-white/10 bg-white/[0.035] p-4 sm:p-5">
      <div className="mb-5 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h2 className="text-base font-semibold text-white">Workflow Configuration</h2>
          <p className="mt-1 text-sm text-slate-400">
            Configure the AI workflow, attach source files, and define the output.
          </p>
        </div>
        <button
          onClick={handleStart}
          className="rounded-md bg-blue-500 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-blue-400 disabled:cursor-wait disabled:bg-blue-500/50"
          disabled={isStarting}
        >
          {isStarting ? "Starting..." : "Start Workflow"}
        </button>
      </div>

      <div className="grid gap-3 sm:grid-cols-2 2xl:grid-cols-4">
        {fields.map((field) => (
          <label key={field.key} className="block">
            <span className="mb-2 block text-xs font-medium text-slate-400">{field.label}</span>
            <select
              value={form[field.key]}
              onChange={(event) => updateField(field.key, event.target.value)}
              className="h-11 w-full rounded-md border border-white/10 bg-[#07111f] px-3 text-sm text-slate-100 outline-none transition hover:border-blue-300/30 focus:border-blue-300/60"
            >
              {field.options.map((option) => (
                <option key={option}>{option}</option>
              ))}
            </select>
          </label>
        ))}
      </div>

      <div className="mt-4 grid gap-4 xl:grid-cols-[0.8fr_1.2fr]">
        <FileUpload files={form.files} onFilesChange={(files) => updateField("files", files)} />
        <PromptInput value={form.prompt} onChange={(value) => updateField("prompt", value)} />
      </div>
    </section>
  );
}
