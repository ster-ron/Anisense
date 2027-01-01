import { useState } from "react";

// Labelled input for the signed-out pages. Password fields get a show/hide toggle.
export default function AuthField({ id, label, type = "text", ...inputProps }) {
  const [visible, setVisible] = useState(false);
  const isPassword = type === "password";

  return (
    <div>
      <label htmlFor={id} className="mb-1.5 block text-sm font-medium text-paper">{label}</label>
      <div className="relative">
        <input
          id={id}
          name={id}
          type={isPassword && visible ? "text" : type}
          className={`input-field ${isPassword ? "pr-16" : ""}`}
          style={{
            color: "#000000",
            WebkitTextFillColor: "#000000",
            caretColor: "#000000",
            backgroundColor: "#ffffff",
            opacity: 1,
          }}
          required
          {...inputProps}
        />
        {isPassword && (
          <button
            type="button"
            onClick={() => setVisible((v) => !v)}
            aria-label={visible ? "Hide password" : "Show password"}
            className="absolute inset-y-0 right-0 px-4 text-xs font-medium text-muted transition hover:text-paper"
          >
            {visible ? "Hide" : "Show"}
          </button>
        )}
      </div>
    </div>
  );
}
