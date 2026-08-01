import Sidebar from "../components/Sidebar.jsx";
import Header from "../components/Header.jsx";
import WorkflowProgress from "../components/WorkflowProgress.jsx";
import ActiveAgentsPanel from "../components/ActiveAgentsPanel.jsx";
import ReportCard from "../components/ReportCard.jsx";

const progressSteps = [
  { label: "Initiated", status: "complete" },
  { label: "Data Collection", status: "complete" },
  { label: "Financial Analysis", status: "active" },
  { label: "Valuation & Sensitivity", status: "pending" },
  { label: "Report Generation", status: "pending" },
  { label: "Human Review", status: "pending" },
];

const agents = [
  { name: "Orchestrator Agent", status: "active" },
  { name: "Valuation Agent", status: "active" },
  { name: "Research Agent", status: "idle" },
  { name: "Compliance Agent", status: "idle" },
];

export default function DashboardLayout({ children, onSignOut, activeTab, onTabChange }) {
  return (
    <div className="min-h-screen overflow-hidden bg-slate-950/60 text-slate-100">
      <div className="flex min-h-screen">
        <Sidebar activeTab={activeTab} onTabChange={onTabChange} />

        <div className="flex min-w-0 flex-1 flex-col">
          <Header onSignOut={onSignOut} />

          <div className="grid min-h-0 flex-1 grid-cols-1 gap-4 px-4 pb-4 lg:grid-cols-[minmax(0,1fr)_19rem]">
            <main className="min-w-0 overflow-hidden rounded-lg border border-white/10 bg-[#07101d]/78">
              {children}
            </main>

            <aside className="hidden min-h-0 space-y-4 overflow-y-auto rounded-lg border border-white/10 bg-[#070d18]/78 p-4 xl:block">
              <WorkflowProgress steps={progressSteps} />
              <ActiveAgentsPanel agents={agents} />
              <ReportCard
                compact
                title="ABC_DCF_Valuation.pdf"
                type="Valuation Report"
                status="Ready for review"
              />
            </aside>
          </div>
        </div>
      </div>
    </div>
  );
}
