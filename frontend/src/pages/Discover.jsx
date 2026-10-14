import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import client from "../api/client";

export default function Discover() {
  const [anime, setAnime] = useState([]);
  const [q, setQ] = useState("");
  const [loading, setLoading] = useState(true);

  const load = (query = "") => {
    setLoading(true);
    client.get("/anime", { params: query ? { q: query } : {} })
      .then((res) => setAnime(res.data))
      .finally(() => setLoading(false));
  };

  useEffect(() => { load(); }, []);

  const submit = (e) => {
    e.preventDefault();
    load(q);
  };

  return (
    <div>
      <h1 className="font-display text-3xl mb-1">Discover</h1>
      <p className="text-muted mb-6">Search the catalog or browse everything available.</p>

      <form onSubmit={submit} className="mb-6 flex gap-2">
        <input
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Search by title…"
          className="flex-1 border border-line bg-transparent px-3 py-2 rounded-sm focus:outline-none focus:border-jade"
        />
        <button className="bg-jade text-paper px-4 rounded-sm">Search</button>
      </form>

      {loading ? (
        <p className="text-muted text-sm">Loading…</p>
      ) : anime.length === 0 ? (
        <p className="text-sm text-muted">No anime found. Try a different search.</p>
      ) : (
        <div className="grid sm:grid-cols-2 md:grid-cols-3 gap-3">
          {anime.map((a) => (
            <Link
              to={`/anime/${a.id}`}
              key={a.id}
              className="border border-line rounded-sm p-4 hover:border-jade transition-colors"
            >
              <p className="font-medium">{a.title}</p>
              <p className="text-xs text-muted mt-1">
                {a.release_year} · {a.episodes ? `${a.episodes} eps` : "—"}
              </p>
              <div className="flex flex-wrap gap-1 mt-2">
                {a.genres.slice(0, 3).map((g) => (
                  <span key={g.id} className="text-[11px] bg-line/60 px-2 py-0.5 rounded-full">
                    {g.name}
                  </span>
                ))}
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
