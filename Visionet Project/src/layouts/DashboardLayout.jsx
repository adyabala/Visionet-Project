import Sidebar from "../components/Sidebar.jsx";
import Header from "../components/Header.jsx";

export default function DashboardLayout({ children, onSignOut, activeTab, onTabChange }) {
  return (
    <div className="min-h-screen overflow-hidden bg-slate-950/60 text-slate-100">
      <div className="flex min-h-screen">
        <Sidebar activeTab={activeTab} onTabChange={onTabChange} />

        <div className="flex min-w-0 flex-1 flex-col">
          <Header onSignOut={onSignOut} />

          <div className="grid min-h-0 flex-1 grid-cols-1 gap-4 px-4 pb-4">
            <main className="min-w-0 overflow-hidden rounded-lg border border-white/10 bg-[#07101d]/78">
              {children}
            </main>
          </div>
        </div>
      </div>
    </div>
  );
}
