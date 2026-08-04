import { useState } from "react";
import DashboardLayout from "./layouts/DashboardLayout.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import FinancialPrediction from "./pages/FinancialPrediction.jsx";
import HtmlConverter from "./components/HtmlConverter.jsx";
import ReportGenerationWorkspace from "./components/ReportGenerationWorkspace.jsx";
import ChatWorkspace from "./components/ChatWorkspace.jsx";
import Login from "./pages/Login.jsx";
import Register from "./pages/Register.jsx";

// Simple Settings Workspace Component
function SettingsWorkspace() {
  return (
    <div className="p-6 space-y-6 h-full min-h-[calc(100vh-5.75rem)] overflow-y-auto">
      <h2 className="text-xl font-bold text-white mb-4">Platform Settings</h2>
      <div className="rounded-lg border border-white/10 bg-white/[0.04] p-5 space-y-4">
        <div className="flex items-center justify-between border-b border-white/5 pb-4">
          <div>
            <div className="text-sm font-medium text-white">API Configuration</div>
            <div className="text-xs text-slate-400 mt-1">Configure active model connection keys and endpoint settings.</div>
          </div>
          <span className="rounded bg-blue-500/10 px-2 py-1 text-xs text-blue-200 ring-1 ring-blue-400/20">Active</span>
        </div>
        <div className="flex items-center justify-between">
          <div>
            <div className="text-sm font-medium text-white">Groq Llama 3.3 70B Model</div>
            <div className="text-xs text-slate-400 mt-1">Currently used for chat orchestration and report generation.</div>
          </div>
          <span className="text-xs text-slate-500 font-medium">Connected</span>
        </div>
      </div>
    </div>
  );
}

export default function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [authView, setAuthView] = useState("login");
  const [activeTab, setActiveTab] = useState("Dashboard");

  const [latestAnalysis, setLatestAnalysis] = useState(() => {
    const saved = localStorage.getItem("latest_financial_analysis");
    return saved ? JSON.parse(saved) : null;
  });

  const handleSetLatestAnalysis = (data) => {
    setLatestAnalysis(data);
    localStorage.setItem("latest_financial_analysis", JSON.stringify(data));
  };

  const handleSignOut = () => {
    setIsAuthenticated(false);
    setAuthView("login");
    setActiveTab("Dashboard");
  };

  if (!isAuthenticated) {
    return authView === "login" ? (
      <Login
        onLogin={() => setIsAuthenticated(true)}
        onCreateAccount={() => setAuthView("register")}
      />
    ) : (
      <Register
        onRegister={() => setIsAuthenticated(true)}
        onSignIn={() => setAuthView("login")}
      />
    );
  }

  return (
    <DashboardLayout
      onSignOut={handleSignOut}
      activeTab={activeTab}
      onTabChange={setActiveTab}
    >
      {activeTab === "HTML Converter" ? (
        <HtmlConverter />
      ) : activeTab === "Financial Prediction" ? (
        <FinancialPrediction onAnalysisComplete={handleSetLatestAnalysis} />
      ) : activeTab === "Financial Reports" ? (
        <ReportGenerationWorkspace />
      ) : activeTab === "Chat Workspace" ? (
        <div className="p-4 sm:p-6 h-full min-h-[calc(100vh-5.75rem)] overflow-y-auto">
          <ChatWorkspace />
        </div>
      ) : activeTab === "Settings" ? (
        <SettingsWorkspace />
      ) : (
        <Dashboard onTabChange={setActiveTab} latestAnalysis={latestAnalysis} />
      )}
    </DashboardLayout>
  );
}
