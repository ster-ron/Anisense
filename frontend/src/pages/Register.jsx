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
    <div className="min-h-screen flex items-center justify-center bg-ink">
      <div className="bg-paper w-full max-w-sm p-8 rounded-sm">
        <h1 className="font-display text-3xl mb-1">Join AniSense</h1>
        <p className="text-sm text-muted mb-6">Track, reflect on, and rediscover what you watch.</p>
        {error && <p className="text-rose text-sm mb-4">{error}</p>}
        <form onSubmit={submit} className="space-y-4">
          {["username", "email", "password"].map((field) => (
            <div key={field}>
              <label className="block text-xs text-muted mb-1 capitalize">{field}</label>
              <input
                type={field === "password" ? "password" : "text"}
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
