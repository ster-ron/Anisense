import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Login() {
  const { login } = useAuth();
  const nav = useNavigate();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await login(username, password);
      nav("/");
    } catch {
      setError("That username or password didn't work.");
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-ink">
      <div className="bg-paper w-full max-w-sm p-8 rounded-sm">
        <h1 className="font-display text-3xl mb-1">AniSense</h1>
        <p className="text-sm text-muted mb-6">Welcome back. Pick up where you left off.</p>
        {error && <p className="text-rose text-sm mb-4">{error}</p>}
        <form onSubmit={submit} className="space-y-4">
          <div>
            <label className="block text-xs text-muted mb-1">Username</label>
            <input
              className="w-full border border-line bg-transparent px-3 py-2 rounded-sm focus:outline-none focus:border-jade"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
            />
          </div>
          <div>
            <label className="block text-xs text-muted mb-1">Password</label>
            <input
              type="password"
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
        <p className="text-sm text-muted mt-5">
          New here? <Link to="/register" className="text-jade underline">Create an account</Link>
        </p>
      </div>
    </div>
  );
}
