import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import client from "../api/client";
import { useAuth } from "../context/AuthContext";

export default function Dashboard() {
  const { user } = useAuth();
  const [watching, setWatching] = useState([]);
  const [recs, setRecs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      client.get("/library?status=watching"),
      client.get("/recommendations?limit=4"),
    ])
      .then(([lib, rec]) => {
        setWatching(lib.data);
        setRecs(rec.data);
      })
      .finally(() => setLoading(false));
  }, []);

  return (
    <div>
      <header className="mb-9 flex items-end justify-between gap-4">
        <div>
          <p className="eyebrow mb-2">Today’s notes</p>
          <h1 className="page-heading">Welcome back, {user?.username}</h1>
          <p className="mt-2 text-sm text-muted">Here’s where your watch journey stands.</p>
        </div>
        <Link to="/discover" className="primary-button hidden sm:inline-flex">
          Discover anime
          <span aria-hidden="true">→</span>
        </Link>
      </header>

      <section className="mb-10">
        <div className="mb-4 flex items-end justify-between">
          <div>
            <p className="eyebrow mb-1">In progress</p>
            <h2 className="font-display text-2xl">Continue watching</h2>
          </div>
          <Link to="/library" className="text-xs font-medium text-jade hover:underline">View library</Link>
        </div>
        {loading ? (
          <div className="grid gap-3 sm:grid-cols-2">
            {[1, 2].map((n) => <div key={n} className="h-36 animate-pulse rounded-2xl border border-line bg-white/30"/>)}
          </div>
        ) : watching.length === 0 ? (
          <div className="surface rounded-2xl px-6 py-8">
            <p className="font-display text-xl">A fresh episode awaits</p>
            <p className="mt-1 text-sm text-muted">Nothing is in progress yet. <Link to="/discover" className="font-medium text-jade underline underline-offset-4">Find something to start</Link>.</p>
          </div>
        ) : (
          <div className="grid gap-4 sm:grid-cols-2">
            {watching.map((w) => (
              <Link
                to={`/anime/${w.anime.id}`}
                key={w.id}
                className="group relative overflow-hidden rounded-2xl border border-line bg-ink p-5 text-paper shadow-[0_10px_30px_rgba(20,23,28,0.08)] transition duration-300 hover:-translate-y-1 hover:shadow-[0_16px_35px_rgba(20,23,28,0.14)]"
              >
                <div className="absolute -right-10 -top-14 h-36 w-36 rounded-full bg-jade/20 blur-2xl"/>
                <p className="relative max-w-[85%] font-display text-xl">{w.anime.title}</p>
                <div className="relative mt-7 flex items-center justify-between text-xs text-paper/65">
                  <span>Episode {w.progress}{w.anime.episodes ? ` of ${w.anime.episodes}` : ""}</span>
                  <span className="rounded-full bg-white/10 px-2 py-1 text-paper/80">Continue</span>
                </div>
                <div className="relative mt-3 h-1.5 overflow-hidden rounded-full bg-white/10">
                  <div
                    className="h-full rounded-full bg-lantern"
                    style={{
                      width: w.anime.episodes
                        ? `${Math.min(100, (w.progress / w.anime.episodes) * 100)}%`
                        : "10%",
                    }}
                  />
                </div>
              </Link>
            ))}
          </div>
        )}
      </section>

      <section>
        <div className="flex items-baseline justify-between mb-3">
          <h2 className="font-display text-xl">Picked for you</h2>
          <Link to="/discover" className="text-xs text-jade underline">See all</Link>
        </div>
        {loading ? (
          <p className="text-muted text-sm">Loading…</p>
        ) : (
          <div className="grid sm:grid-cols-2 gap-3">
            {recs.map((r) => (
              <Link
                to={`/anime/${r.anime.id}`}
                key={r.id}
                className="border border-line rounded-sm p-4 hover:border-lantern transition-colors"
              >
                <p className="font-medium">{r.anime.title}</p>
                <p className="text-xs text-muted mt-1">{r.reason}</p>
              </Link>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
