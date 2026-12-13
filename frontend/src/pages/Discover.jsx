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
    <div className="cinematic-page">
      <header className="catalog-header mb-7">
        <div>
          <p className="hero-kicker mb-2">THE CATALOG</p>
          <h1 className="page-heading text-[#eee6d7]">Discover</h1>
        </div>
        <p className="mt-3 max-w-md text-sm text-white/40 sm:mt-0">Search for a title or let curiosity lead.</p>
      </header>

      <form onSubmit={submit} className="catalog-search mb-7 flex gap-2 p-2">
        <input
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Search by title…"
          className="min-w-0 flex-1 bg-transparent px-4 py-3 text-sm text-[#eee6d7] outline-none placeholder:text-white/30"
        />
        <button className="hero-primary min-w-0 px-5">Search</button>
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
              className="catalog-card group relative min-h-44 overflow-hidden p-5"
            >
              <div className="absolute right-4 top-4 flex h-8 w-8 items-center justify-center border border-white/10 text-[#b95b43] transition group-hover:border-[#b95b43] group-hover:bg-[#b95b43] group-hover:text-white">↗</div>
              <p className="max-w-[80%] font-display text-xl leading-snug text-[#eee6d7]">{a.title}</p>
              <p className="mt-2 text-xs uppercase tracking-[0.12em] text-white/35">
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
