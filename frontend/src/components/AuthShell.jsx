// Shared frame for the signed-out pages (login, register, forgot password).
export default function AuthShell({ kicker, title, subtitle, error, children, footer }) {
  return (
    <div className="auth-shell">
      <aside className="auth-aside">
        <Brand />
        <div>
          <p className="hero-kicker">Your anime journal</p>
          <p className="auth-headline">Stories worth remembering</p>
          <p className="mt-5 max-w-sm text-base leading-7 text-paper/80">
            Track what you watch, keep notes on the episodes that stay with you, and find what to watch next.
          </p>
        </div>
      </aside>

      <main className="auth-main">
        <div className="w-full max-w-sm">
          <div className="mb-10 lg:hidden">
            <Brand />
          </div>
          <p className="hero-kicker mb-2">{kicker}</p>
          <h1 className="page-heading text-paper">{title}</h1>
          <p className="mt-2 text-sm text-muted">{subtitle}</p>
          {error && <p role="alert" className="auth-error">{error}</p>}
          <div className="mt-7">{children}</div>
          <p className="mt-7 text-sm text-muted">{footer}</p>
        </div>
      </main>
    </div>
  );
}

function Brand() {
  return (
    <div className="flex items-center gap-3">
      <div className="flex h-10 w-10 items-center justify-center rounded-sm border border-[#b95b43]/60 font-display text-xl text-paper">A</div>
      <span className="font-display text-2xl leading-none text-paper">AniSense</span>
    </div>
  );
}
