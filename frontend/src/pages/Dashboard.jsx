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
      <h1 className="font-display text-3xl mb-1">Welcome back, {user?.username}</h1>
      <p className="text-muted mb-8">Here's where things stand.</p>

      <section className="mb-10">
        <h2 className="font-display text-xl mb-3">Continue watching</h2>
        {loading ? (
          <p className="text-muted text-sm">Loading…</p>
        ) : watching.length === 0 ? (
          <p className="text-sm text-muted">
            Nothing in progress. <Link to="/discover" className="text-jade underline">Find something to start</Link>.
          </p>
        ) : (
          <div className="grid sm:grid-cols-2 gap-3">
            {watching.map((w) => (
              <Link
                to={`/anime/${w.anime.id}`}
                key={w.id}
                className="border border-line rounded-sm p-4 hover:border-jade transition-colors"
              >
                <p className="font-medium">{w.anime.title}</p>
                <p className="text-xs text-muted mt-1">
                  Episode {w.progress}{w.anime.episodes ? ` of ${w.anime.episodes}` : ""}
                </p>
                <div className="w-full h-1.5 bg-line rounded-full mt-2 overflow-hidden">
                  <div
                    className="h-full bg-jade"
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
