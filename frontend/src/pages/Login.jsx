import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Login() {
  const { login, startDemo } = useAuth();
  const nav = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await login(email, password);
      nav("/");
    } catch {
      setError("That email or password didn't work.");
    }
  };

  return (
    <div className="relative flex min-h-screen items-center justify-center overflow-hidden bg-ink p-5">
      <div className="absolute -left-24 -top-24 h-72 w-72 rounded-full bg-jade/20 blur-3xl"/>
      <div className="absolute -bottom-32 right-0 h-96 w-96 rounded-full bg-lantern/10 blur-3xl"/>
      <div className="relative w-full max-w-md rounded-[28px] border border-white/10 bg-paper p-7 shadow-[0_30px_80px_rgba(0,0,0,0.28)] sm:p-9">
        <div className="mb-8 flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-ink font-display text-xl text-paper">A</div>
          <div>
            <h1 className="font-display text-2xl leading-none">AniSense</h1>
            <p className="mt-1 text-[10px] uppercase tracking-[0.16em] text-muted">Stories worth remembering</p>
          </div>
        </div>
        <p className="mb-6 text-sm text-muted">Welcome back. Pick up where you left off.</p>
        {error && <p className="text-rose text-sm mb-4">{error}</p>}
        <form onSubmit={submit} className="space-y-4">
          <div>
            <label className="block text-xs text-muted mb-1">Email</label>
            <input
              type="email"
              autoComplete="email"
              className="w-full border border-line bg-transparent px-3 py-2 rounded-sm focus:outline-none focus:border-jade"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>
          <div>
            <label className="block text-xs text-muted mb-1">Password</label>
            <input
              type="password"
              autoComplete="current-password"
              className="w-full border border-line bg-transparent px-3 py-2 rounded-sm focus:outline-none focus:border-jade"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>
          <button className="w-full bg-jade text-paper py-2 rounded-sm hover:opacity-90">
            Sign in
          </button>
        </form>
        {(import.meta.env.DEV || import.meta.env.VITE_DEMO_MODE === "true") && (
          <div className="mt-5 border-t border-line pt-5">
            <button
              type="button"
              onClick={() => {
                startDemo();
                nav("/");
              }}
              className="w-full rounded-xl border border-jade/30 bg-jade/5 px-4 py-3 text-sm font-medium text-jade transition hover:bg-jade/10"
            >
              Explore with demo data
            </button>
            <p className="mt-2 text-center text-xs text-muted">No account or database connection needed.</p>
          </div>
        )}
        <p className="text-sm text-muted mt-5">
          New here? <Link to="/register" className="text-jade underline">Create an account</Link>
        </p>
      </div>
    </div>
  );
}
