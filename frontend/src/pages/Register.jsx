import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Register() {
  const { register } = useAuth();
  const nav = useNavigate();
  const [form, setForm] = useState({ username: "", email: "", password: "" });
  const [error, setError] = useState("");

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await register(form.username, form.email, form.password);
      nav("/onboarding");
    } catch (err) {
      setError(err?.response?.data?.detail || "Couldn't create that account.");
    }
  };

  return (
    <div className="relative flex min-h-screen items-center justify-center overflow-hidden bg-ink p-5">
      <div className="absolute -left-24 -top-24 h-72 w-72 rounded-full bg-jade/20 blur-3xl"/>
      <div className="relative w-full max-w-md rounded-[28px] border border-white/10 bg-paper p-7 shadow-[0_30px_80px_rgba(0,0,0,0.28)] sm:p-9">
        <p className="eyebrow mb-3">New story</p>
        <h1 className="font-display text-3xl mb-1">Join AniSense</h1>
        <p className="text-sm text-muted mb-6">Track, reflect on, and rediscover what you watch.</p>
        {error && <p className="text-rose text-sm mb-4">{error}</p>}
        <form onSubmit={submit} className="space-y-4">
          {["username", "email", "password"].map((field) => (
            <div key={field}>
              <label className="block text-xs text-muted mb-1 capitalize">{field}</label>
              <input
                type={field === "password" ? "password" : "text"}
                minLength={field === "username" ? 3 : field === "password" ? 8 : undefined}
                maxLength={field === "username" ? 30 : field === "password" ? 128 : undefined}
                autoComplete={field === "password" ? "new-password" : field === "email" ? "email" : "username"}
                className="w-full border border-line bg-transparent px-3 py-2 rounded-sm focus:outline-none focus:border-jade"
                value={form[field]}
                onChange={(e) => setForm({ ...form, [field]: e.target.value })}
                required
              />
            </div>
          ))}
          <button className="w-full bg-jade text-paper py-2 rounded-sm hover:opacity-90">
            Create account
          </button>
        </form>
        <p className="text-sm text-muted mt-5">
          Already have one? <Link to="/login" className="text-jade underline">Sign in</Link>
        </p>
      </div>
    </div>
  );
}
