import { useState } from "react";
import DashboardLayout from "./layouts/DashboardLayout.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import FinancialPrediction from "./pages/FinancialPrediction.jsx";
import HtmlConverter from "./components/HtmlConverter.jsx";
import ReportGenerationWorkspace from "./components/ReportGenerationWorkspace.jsx";
import Login from "./pages/Login.jsx";
import Register from "./pages/Register.jsx";

export default function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [authView, setAuthView] = useState("login");
  const [activeTab, setActiveTab] = useState("Dashboard");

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
        <FinancialPrediction />
      ) : activeTab === "Financial Reports" || activeTab === "AI Agents" ? (
        <ReportGenerationWorkspace />
      ) : (
        <Dashboard onTabChange={setActiveTab} />
      )}
    </DashboardLayout>
  );
}
