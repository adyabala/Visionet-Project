import ReactMarkdown from "react-markdown";

export default function MessageBubble({ message }) {
  const isUser = message.sender === "user";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
      <div
        className={`max-w-[44rem] rounded-2xl px-4 py-3 text-sm leading-6 ${
          isUser
            ? "rounded-br-md bg-blue-500 text-white"
            : "rounded-bl-md border border-white/10 bg-white/[0.045] text-slate-200"
        }`}
      >
        {isUser ? (
          <p className="whitespace-pre-wrap">{message.text}</p>
        ) : (
          <div className="markdown-content">
            <ReactMarkdown>{message.text}</ReactMarkdown>
          </div>
        )}

        {message.attachment && (
          <div className="mt-3 rounded-md border border-white/15 bg-black/10 px-3 py-2 text-xs text-blue-100">
            Attachment: {message.attachment}
          </div>
        )}

        {message.updates && (
          <div className="mt-3 space-y-2">
            {message.updates.map((update, index) => (
              <div key={update} className="flex items-center gap-2 text-xs text-slate-400">
                <span
                  className={`h-1.5 w-1.5 rounded-full ${
                    index === message.updates.length - 1 ? "bg-blue-300" : "bg-emerald-300"
                  }`}
                />
                {update}
              </div>
            ))}
          </div>
        )}

        {message.report && (
          <div className="mt-3 rounded-md border border-blue-300/20 bg-blue-400/10 px-3 py-2 text-xs text-blue-100">
            Generated report: {message.report.title}
          </div>
        )}
      </div>
    </div>
  );
}
