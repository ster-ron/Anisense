import { NavLink, Outlet, Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { isDemoMode } from "../api/demoMode";

const navItems = [
  { to: "/", label: "Dashboard", end: true, icon: "grid" },
  { to: "/discover", label: "Discover", icon: "compass" },
  { to: "/library", label: "Library", icon: "book" },
  { to: "/journal", label: "Journal", icon: "journal" },
  { to: "/elsie", label: "Elsie", icon: "spark" },
];

function Icon({ name }) {
  const paths = {
    grid: <><rect x="3" y="3" width="7" height="7" rx="2"/><rect x="14" y="3" width="7" height="7" rx="2"/><rect x="3" y="14" width="7" height="7" rx="2"/><rect x="14" y="14" width="7" height="7" rx="2"/></>,
    compass: <><circle cx="12" cy="12" r="9"/><path d="m15.5 8.5-2 5-5 2 2-5z"/></>,
    book: <><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V4H6.5A2.5 2.5 0 0 0 4 6.5z"/><path d="M4 6.5v13A2.5 2.5 0 0 0 6.5 22H20v-5"/></>,
    journal: <><path d="M5 3h14v18H5z"/><path d="M9 3v18M12 8h4M12 12h4"/></>,
    spark: <><path d="m12 3 1.7 4.3L18 9l-4.3 1.7L12 15l-1.7-4.3L6 9l4.3-1.7z"/><path d="m19 15 .8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/></>,
  };
  return <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" className="h-[18px] w-[18px]">{paths[name]}</svg>;
}

export default function Layout() {
  const { user, logout } = useAuth();
  const demoMode = isDemoMode();

  return (
    <div className="app-shell min-h-screen md:grid md:grid-cols-[248px_minmax(0,1fr)]">
      <aside className="app-sidebar z-20 border-b border-white/10 px-4 py-3 backdrop-blur-xl md:sticky md:top-0 md:flex md:h-screen md:flex-col md:border-b-0 md:border-r md:px-5 md:py-6">
        <div className="flex items-center justify-between md:block">
          <Link to="/" className="group block">
            <div className="flex items-center gap-2.5">
              <div className="flex h-9 w-9 items-center justify-center rounded-sm border border-[#b95b43]/50 text-[#e8dfd0]">
                <span className="font-display text-lg">A</span>
              </div>
              <div>
                <h1 className="font-display text-xl leading-none text-[#eee6d7]">AniSense</h1>
                <p className="mt-1 text-[10px] uppercase tracking-[0.16em] text-white/35">Your stories, remembered</p>
              </div>
            </div>
          </Link>
          <button onClick={logout} className="icon-button md:hidden" aria-label="Sign out">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" className="h-4 w-4"><path d="M10 17l5-5-5-5M15 12H3M14 3h7v18h-7"/></svg>
          </button>
        </div>

        <nav className="mt-3 flex items-center justify-between gap-1 md:mt-10 md:flex-col md:items-stretch" aria-label="Main navigation">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) =>
                `group flex min-w-0 flex-1 items-center justify-center gap-2.5 rounded-xl px-2 py-2.5 text-xs font-medium transition md:flex-none md:justify-start md:px-3.5 md:py-3 md:text-sm ${
                  isActive
                    ? "bg-[#b95b43] text-white shadow-[0_8px_20px_rgba(185,91,67,0.16)]"
                    : "text-white/45 hover:bg-white/[0.06] hover:text-white"
                }`
              }
            >
              <Icon name={item.icon} />
              <span className="hidden md:inline">{item.label}</span>
              <span className="sr-only md:hidden">{item.label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="mt-auto hidden border-t border-white/10 pt-5 md:block">
          <div className="mb-4 flex items-center gap-3 px-2">
            <div className="flex h-9 w-9 items-center justify-center rounded-full border border-[#b95b43]/40 font-display text-sm text-[#e8dfd0]">
              {user?.username?.slice(0, 1).toUpperCase()}
            </div>
            <div className="min-w-0">
              <p className="truncate text-sm font-medium text-[#eee6d7]">{user?.username}</p>
              <p className="text-[11px] text-white/35">Anime journal</p>
            </div>
          </div>
          <button onClick={logout} className="px-2 text-xs text-white/35 transition hover:text-[#d08a69]">
            Sign out
          </button>
        </div>
      </aside>
      <main className="min-w-0 px-4 py-7 sm:px-6 md:px-10 md:py-10 xl:px-14">
        <div className="mx-auto max-w-[1180px]">
          {demoMode && (
            <div className="mb-6 flex flex-wrap items-center justify-between gap-2 rounded-xl border border-lantern/30 bg-lantern/10 px-4 py-3 text-xs text-ink">
              <span><strong>Demo mode</strong> · Sample data only; changes are not saved.</span>
              <button onClick={logout} className="font-semibold text-jade underline underline-offset-2">Exit demo</button>
            </div>
          )}
          <Outlet />
        </div>
      </main>
    </div>
  );
}
