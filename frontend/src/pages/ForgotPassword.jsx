import { useState } from "react";
import { Link, useLocation } from "react-router-dom";
import AuthField from "../components/AuthField";
import AuthShell from "../components/AuthShell";
import { useAuth } from "../context/AuthContext";

const ERROR_MESSAGES = {
  "auth/invalid-email": "That doesn't look like a valid email address.",
  "auth/too-many-requests": "Too many attempts. Wait a few minutes, then try again.",
  "auth/network-request-failed": "Couldn't connect. Check your internet connection and try again.",
};

export default function ForgotPassword() {
  const { resetPassword } = useAuth();
  const [email, setEmail] = useState(useLocation().state?.email || "");
  const [sentTo, setSentTo] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await resetPassword(email);
      setSentTo(email);
    } catch (err) {
      setError(ERROR_MESSAGES[err?.code] || "Couldn't send the email right now. Try again later.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <AuthShell
      kicker="Account help"
      title={sentTo ? "Check your email" : "Reset password"}
      subtitle={sentTo ? "The link opens a page where you can choose a new password." : "We'll email you a link to choose a new one."}
      error={error}
      footer={<Link to="/login" className="auth-link">Back to sign in</Link>}
    >
      {sentTo ? (
        <div role="status" className="space-y-5 text-sm leading-6 text-paper">
          {/* Says "if", so nobody can use this page to find out who has an account. */}
          <p>
            If <strong className="break-words">{sentTo}</strong> has an AniSense account, a reset link is on its way.
            It can take a few minutes, so check your spam folder too.
          </p>
          <button type="button" onClick={() => setSentTo("")} className="hero-secondary w-full">
            Send again or change email
          </button>
        </div>
      ) : (
        <form onSubmit={submit} className="space-y-5">
          <AuthField
            id="email"
            label="Email"
            type="email"
            autoComplete="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
          />
          <button disabled={submitting} className="hero-primary w-full">
            {submitting ? "Sending…" : "Send reset link"}
          </button>
        </form>
      )}
    </AuthShell>
  );
}
