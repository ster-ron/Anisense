import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import AuthField from "../components/AuthField";
import AuthShell from "../components/AuthShell";
import { useAuth } from "../context/AuthContext";

const WRONG_CREDENTIALS = "That email or password didn't work.";

const ERROR_MESSAGES = {
  "auth/invalid-credential": WRONG_CREDENTIALS,
  "auth/invalid-email": WRONG_CREDENTIALS,
  "auth/user-not-found": WRONG_CREDENTIALS,
  "auth/wrong-password": WRONG_CREDENTIALS,
  "auth/too-many-requests": "Too many attempts. Wait a few minutes, then try again.",
  "auth/network-request-failed": "Couldn't connect. Check your internet connection and try again.",
};

export default function Login() {
  const { login, startDemo } = useAuth();
  const nav = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await login(email, password);
      nav("/");
    } catch (err) {
      const noProfile = err?.response?.status === 401;
      setError(
        ERROR_MESSAGES[err?.code]
          || (noProfile && "This sign-in isn't linked to an AniSense profile.")
          || "Sign-in isn't available right now. Try again later.",
      );
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <AuthShell
      kicker="Welcome back"
      title="Sign in"
      subtitle="Pick up where you left off."
      error={error}
      footer={<>New here? <Link to="/register" className="auth-link">Create an account</Link></>}
    >
      <form onSubmit={submit} className="space-y-5">
        <AuthField
          id="email"
          label="Email"
          type="email"
          autoComplete="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />
        <AuthField
          id="password"
          label="Password"
          type="password"
          autoComplete="current-password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
        <p className="text-right text-sm">
          <Link to="/forgot-password" state={{ email }} className="auth-link">Forgot password?</Link>
        </p>
        <button disabled={submitting} className="hero-primary w-full">
          {submitting ? "Signing in…" : "Sign in"}
        </button>
      </form>
      <div className="mt-6 border-t border-line pt-6">
        <button
          type="button"
          onClick={() => {
            startDemo();
            nav("/");
          }}
          className="hero-secondary w-full"
        >
          Continue as demo
        </button>
        <p className="mt-2.5 text-center text-xs text-muted">No account or database connection needed.</p>
      </div>
    </AuthShell>
  );
}
