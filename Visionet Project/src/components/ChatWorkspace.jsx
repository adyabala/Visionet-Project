import { useState } from "react";
import MessageBubble from "./MessageBubble.jsx";
import ReportCard from "./ReportCard.jsx";

const initialMessages = [
  {
    id: 1,
    sender: "user",
    text: "Generate a DCF valuation for ABC Corp and highlight assumptions that require review.",
    attachment: "ABC_FY2025_Financials.xlsx",
  },
  {
    id: 2,
    sender: "agent",
    text: "Workflow initiated. I am collecting financial statements, normalizing historical cash flows, and preparing comparable company inputs.",
    updates: ["Collecting financial statements...", "Running DCF model...", "Generating valuation summary..."],
    report: {
      title: "ABC_DCF_Valuation.pdf",
      type: "Valuation Report",
      status: "Draft generated",
    },
  },
];

const quickActions = [
  "Explain assumptions",
  "Run sensitivity analysis",
  "Compare with peers",
  "What are the key risks?",
];

export default function ChatWorkspace() {
  const [messages, setMessages] = useState(initialMessages);
  const [draft, setDraft] = useState("");

  const sendMessage = () => {
    if (!draft.trim()) return;
    setMessages((current) => [
      ...current,
      { id: Date.now(), sender: "user", text: draft.trim() },
      {
        id: Date.now() + 1,
        sender: "agent",
        text: "I will incorporate that into the active workflow and update the generated report.",
        updates: ["Reviewing prompt context...", "Updating analysis queue..."],
      },
    ]);
    setDraft("");
  };

  return (
    <section className="mt-4 flex min-h-[38rem] flex-col rounded-lg border border-white/10 bg-[#050b14]/72">
      <div className="border-b border-white/10 px-4 py-4 sm:px-5">
        <div className="flex flex-col gap-1 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h2 className="text-base font-semibold text-white">AI Workflow Workspace</h2>
            <p className="text-sm text-slate-500">Live conversation, workflow state, and generated outputs.</p>
          </div>
          <span className="w-fit rounded-full border border-blue-300/20 bg-blue-400/10 px-3 py-1 text-xs text-blue-200">
            Financial Analysis in progress
          </span>
        </div>
      </div>

      <div className="flex-1 space-y-5 overflow-y-auto p-4 sm:p-5">
        {messages.map((message) => (
          <MessageBubble key={message.id} message={message} />
        ))}

        <div className="max-w-xl">
          <ReportCard
            title="ABC_DCF_Valuation.pdf"
            type="PDF valuation report"
            status="Available"
            showDownload
          />
        </div>
      </div>

      <div className="border-t border-white/10 p-4 sm:p-5">
        <div className="mb-3 flex flex-wrap gap-2">
          {quickActions.map((action) => (
            <button
              key={action}
              onClick={() => setDraft(action)}
              className="rounded-full border border-white/10 bg-white/[0.035] px-3 py-1.5 text-xs text-slate-300 transition hover:border-blue-300/35 hover:text-blue-100"
            >
              {action}
            </button>
          ))}
        </div>

        <div className="flex items-end gap-2 rounded-lg border border-white/10 bg-[#07111f] p-2">
          <button className="h-10 rounded-md border border-white/10 px-3 text-sm text-slate-300 transition hover:border-blue-300/40 hover:text-blue-100">
            Attach
          </button>
          <textarea
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === "Enter" && !event.shiftKey) {
                event.preventDefault();
                sendMessage();
              }
            }}
            rows={1}
            className="max-h-32 min-h-10 flex-1 bg-transparent px-2 py-2 text-sm text-slate-100 outline-none placeholder:text-slate-600"
            placeholder="Ask the agent to refine assumptions, rerun analysis, or explain results..."
          />
          <button
            onClick={sendMessage}
            className="h-10 rounded-md bg-blue-500 px-4 text-sm font-semibold text-white transition hover:bg-blue-400"
          >
            Send
          </button>
        </div>
      </div>
    </section>
  );
}
