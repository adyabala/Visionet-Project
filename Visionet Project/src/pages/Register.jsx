import { useState } from "react";
import AuthInput from "../components/AuthInput.jsx";
import AuthLayout from "../layouts/AuthLayout.jsx";
import api from "../services/api.js";

export default function Register({ onRegister, onSignIn }) {
  const [fullName, setFullName] = useState("");
  const [company, setCompany] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError("");
    setIsLoading(true);
    try {
      const res = await api.post("/api/auth/register", {
        fullName,
        company,
        email,
        password
      });
      if (res.data.status === "success") {
        onRegister();
      } else {
        setError(res.data.message || "Registration failed");
      }
    } catch (err) {
      console.error(err);
      setError(err.response?.data?.error || "Connection error. Ensure backend is running.");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <AuthLayout
      eyebrow="Workspace Setup"
      title="Create your account"
      subtitle="Set up a secure workspace for financial analysis, approvals, agent orchestration, and report generation."
    >
      {error && (
        <div className="mb-4 rounded-md bg-red-500/10 border border-red-500/20 p-3 text-xs text-red-400">
          {error}
        </div>
      )}
      <form onSubmit={handleSubmit} className="space-y-4">
        <div className="grid gap-4 sm:grid-cols-2">
          <AuthInput
            label="Full name"
            value={fullName}
            onChange={setFullName}
            placeholder="Avery Stone"
          />
          <AuthInput
            label="Company"
            value={company}
            onChange={setCompany}
            placeholder="Visionet"
          />
        </div>
        <AuthInput
          label="Work email"
          type="email"
          value={email}
          onChange={setEmail}
          placeholder="name@company.com"
        />
        <AuthInput
          label="Password"
          type="password"
          value={password}
          onChange={setPassword}
          placeholder="Create a secure password"
        />

        <label className="flex items-start gap-2 text-xs leading-5 text-slate-400">
          <input
            type="checkbox"
            required
            className="mt-0.5 h-4 w-4 rounded border-white/10 bg-[#07111f] accent-blue-500"
          />
          I agree to use FinAI for authorized financial workflows and internal enterprise review.
        </label>

        <button 
          disabled={isLoading}
          className="h-11 w-full rounded-md bg-blue-500 text-sm font-semibold text-white transition hover:bg-blue-400 disabled:opacity-50 disabled:cursor-wait"
        >
          {isLoading ? "Creating workspace..." : "Create workspace"}
        </button>
      </form>

      <div className="mt-5 border-t border-white/10 pt-5 text-center text-sm text-slate-400">
        Already have an account?{" "}
        <button
          type="button"
          onClick={onSignIn}
          className="font-medium text-blue-300 transition hover:text-blue-200"
        >
          Sign in
        </button>
      </div>
    </AuthLayout>
  );
}
