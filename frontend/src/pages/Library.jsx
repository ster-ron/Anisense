import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import client from "../api/client";

const TABS = [
  { key: "watching", label: "Watching" },
  { key: "plan_to_watch", label: "Plan to watch" },
  { key: "completed", label: "Completed" },
  { key: "on_hold", label: "On hold" },
  { key: "dropped", label: "Dropped" },
];

export default function Library() {
  const [tab, setTab] = useState("watching");
  const [entries, setEntries] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let current = true;
    setLoading(true);
    client.get("/library", { params: { status: tab } })
      .then((res) => { if (current) setEntries(res.data); })
      .finally(() => { if (current) setLoading(false); });
    return () => { current = false; };
  }, [tab]);

  return (
    <div className="cinematic-page">
      <header className="catalog-header mb-7">
        <div>
          <p className="hero-kicker mb-2">YOUR COLLECTION</p>
          <h1 className="page-heading text-[#eee6d7]">Library</h1>
        </div>
        <p className="mt-3 text-sm text-muted sm:mt-0">{entries.length} {entries.length === 1 ? "title" : "titles"} in this shelf</p>
      </header>
      <div className="mb-7 flex max-w-full gap-2 overflow-x-auto pb-2">
        {TABS.map((t) => (
          <button
            key={t.key}
            onClick={() => setTab(t.key)}
            className={`whitespace-nowrap border px-4 py-2 text-xs uppercase tracking-[0.12em] transition ${
              tab === t.key ? "border-[#b95b43] bg-[#b95b43] text-white" : "border-white/10 text-muted hover:border-[#b95b43]/60 hover:text-white"
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {loading ? (
        <p className="text-muted text-sm">Loading…</p>
      ) : entries.length === 0 ? (
        <div className="surface rounded-2xl px-6 py-10 text-center">
          <p className="font-display text-xl">This shelf is still empty</p>
          <p className="mt-1 text-sm text-muted">Add titles from Discover or their detail pages.</p>
        </div>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2">
          {entries.map((e) => (
            <Link key={e.id} to={`/anime/${e.anime_id}`} className="surface group flex min-h-32 flex-col justify-between rounded-2xl p-5 transition duration-300 hover:-translate-y-1 hover:border-jade/50">
              <p className="font-display text-xl leading-snug">{e.anime.title}</p>
              <p className="mt-5 text-xs font-medium uppercase tracking-[0.12em] text-muted group-hover:text-sage">
                {e.status === "watching" ? `Episode ${e.progress}${e.anime.episodes ? ` / ${e.anime.episodes}` : ""}` : e.status.replace(/_/g, " ")}
              </p>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
