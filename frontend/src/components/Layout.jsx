import { NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const navItems = [
  { to: "/", label: "Dashboard", end: true },
  { to: "/discover", label: "Discover" },
  { to: "/library", label: "Library" },
  { to: "/journal", label: "Journal" },
  { to: "/elsie", label: "Elsie" },
];

export default function Layout() {
  const { user, logout } = useAuth();

  return (
    <div className="min-h-screen flex flex-col md:flex-row">
      <aside className="md:w-56 border-b md:border-b-0 md:border-r border-line px-5 py-6 flex md:flex-col justify-between">
        <div>
          <div className="mb-8">
            <h1 className="font-display text-2xl text-ink">AniSense</h1>
            <p className="text-xs text-muted mt-0.5">your anime, remembered</p>
          </div>
          <nav className="flex md:flex-col gap-1">
            {navItems.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.end}
                className={({ isActive }) =>
                  `px-3 py-2 rounded-sm text-sm transition-colors ${
                    isActive
                      ? "bg-jade text-paper"
                      : "text-ink/70 hover:bg-line/60"
                  }`
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>
        </div>
        <div className="hidden md:block">
          <p className="text-sm text-muted mb-2">{user?.username}</p>
          <button
            onClick={logout}
            className="text-xs text-rose hover:underline"
          >
            Sign out
          </button>
        </div>
      </aside>
      <main className="flex-1 px-6 py-8 md:px-10 md:py-10 max-w-5xl">
        <Outlet />
      </main>
    </div>
  );
}
