import { useState } from "react";
import AuthInput from "../components/AuthInput.jsx";
import AuthLayout from "../layouts/AuthLayout.jsx";

export default function Login({ onLogin, onCreateAccount }) {
  const [email, setEmail] = useState("analyst@finai.com");
  const [password, setPassword] = useState("password");

  const handleSubmit = (event) => {
    event.preventDefault();
    onLogin();
  };

  return (
    <AuthLayout
      eyebrow="Secure Access"
      title="Sign in to FinAI"
      subtitle="Access your AI workflow workspace, active agents, generated reports, and audit-ready outputs."
    >
      <form onSubmit={handleSubmit} className="space-y-4">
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
          placeholder="Enter your password"
        />

        <div className="flex items-center justify-between text-xs">
          <label className="flex items-center gap-2 text-slate-400">
            <input
              type="checkbox"
              defaultChecked
              className="h-4 w-4 rounded border-white/10 bg-[#07111f] accent-blue-500"
            />
            Remember device
          </label>
          <button type="button" className="text-blue-300 transition hover:text-blue-200">
            Forgot password?
          </button>
        </div>

        <button className="h-11 w-full rounded-md bg-blue-500 text-sm font-semibold text-white transition hover:bg-blue-400">
          Sign in
        </button>
      </form>

      <div className="mt-5 border-t border-white/10 pt-5 text-center text-sm text-slate-400">
        New to FinAI?{" "}
        <button
          type="button"
          onClick={onCreateAccount}
          className="font-medium text-blue-300 transition hover:text-blue-200"
        >
          Create an account
        </button>
      </div>
    </AuthLayout>
  );
}
