import WorkflowConfigPanel from "../components/WorkflowConfigPanel.jsx";
import ChatWorkspace from "../components/ChatWorkspace.jsx";

export default function Dashboard({ onTabChange }) {
  return (
    <div className="flex h-full min-h-[calc(100vh-5.75rem)] flex-col overflow-hidden">
      <div className="min-h-0 flex-1 overflow-y-auto p-4 sm:p-6">
        <WorkflowConfigPanel onTabChange={onTabChange} />
        <ChatWorkspace />
      </div>
    </div>
  );
}
