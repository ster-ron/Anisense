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
      <header className="mb-7">
        <p className="eyebrow mb-2">The catalog</p>
        <h1 className="page-heading">Discover</h1>
        <p className="mt-2 text-sm text-muted">Search for a title or let curiosity lead.</p>
      </header>

      <form onSubmit={submit} className="surface mb-7 flex gap-2 rounded-2xl p-2 shadow-[0_10px_35px_rgba(20,23,28,0.04)]">
        <input
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Search by title…"
          className="input-field min-w-0 flex-1 border-0 bg-transparent shadow-none focus:ring-0"
        />
        <button className="primary-button px-5">Search</button>
      </form>

      {loading ? (
        <p className="text-muted text-sm">Loading…</p>
      ) : anime.length === 0 ? (
        <p className="text-sm text-muted">No anime found. Try a different search.</p>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {anime.map((a) => (
            <Link
              to={`/anime/${a.id}`}
              key={a.id}
              className="group surface relative min-h-44 overflow-hidden rounded-2xl p-5 transition duration-300 hover:-translate-y-1 hover:border-jade/50 hover:shadow-[0_16px_35px_rgba(20,23,28,0.08)]"
            >
              <div className="absolute right-4 top-4 flex h-8 w-8 items-center justify-center rounded-full border border-line bg-paper text-muted transition group-hover:border-jade group-hover:bg-jade group-hover:text-paper">↗</div>
              <p className="max-w-[80%] font-display text-xl leading-snug">{a.title}</p>
              <p className="mt-2 text-xs text-muted">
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
