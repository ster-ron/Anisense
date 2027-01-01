import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import AuthField from "../components/AuthField";
import AuthShell from "../components/AuthShell";
import { useAuth } from "../context/AuthContext";

const FIELDS = [
  { id: "username", label: "Username", autoComplete: "username", minLength: 3, maxLength: 30 },
  { id: "email", label: "Email", type: "email", autoComplete: "email" },
  { id: "password", label: "Password", type: "password", autoComplete: "new-password", minLength: 8, maxLength: 128 },
];

export default function Register() {
  const { register } = useAuth();
  const nav = useNavigate();
  const [form, setForm] = useState({ username: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await register(form.username, form.email, form.password);
      nav("/onboarding");
    } catch (err) {
      if (err?.code === "auth/email-already-in-use") {
        setError("That email already has an account. Sign in instead.");
        return;
      }
      // FastAPI sends a list, not a string, when validation fails.
      const detail = err?.response?.data?.detail;
      setError(typeof detail === "string" ? detail : "Couldn't create that account.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <AuthShell
      kicker="New story"
      title="Join AniSense"
      subtitle="Track, reflect on, and rediscover what you watch."
      error={error}
      footer={<>Already have an account? <Link to="/login" className="auth-link">Sign in</Link></>}
    >
      <form onSubmit={submit} className="space-y-5">
        {FIELDS.map((field) => (
          <AuthField
            key={field.id}
            {...field}
            value={form[field.id]}
            onChange={(e) => setForm({ ...form, [field.id]: e.target.value })}
          />
        ))}
        <button disabled={submitting} className="hero-primary w-full">
          {submitting ? "Creating account…" : "Create account"}
        </button>
      </form>
    </AuthShell>
  );
}
