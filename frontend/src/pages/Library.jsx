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
    setLoading(true);
    client.get("/library", { params: { status: tab } })
      .then((res) => setEntries(res.data))
      .finally(() => setLoading(false));
  }, [tab]);

  return (
    <div>
      <h1 className="font-display text-3xl mb-6">Your library</h1>
      <div className="flex flex-wrap gap-2 mb-6">
        {TABS.map((t) => (
          <button
            key={t.key}
            onClick={() => setTab(t.key)}
            className={`px-3 py-1.5 rounded-full text-sm border ${
              tab === t.key ? "bg-jade text-paper border-jade" : "border-line"
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {loading ? (
        <p className="text-muted text-sm">Loading…</p>
      ) : entries.length === 0 ? (
        <p className="text-sm text-muted">Nothing here yet.</p>
      ) : (
        <div className="grid sm:grid-cols-2 gap-3">
          {entries.map((e) => (
            <Link key={e.id} to={`/anime/${e.anime_id}`} className="border border-line rounded-sm p-4 hover:border-jade">
              <p className="font-medium">{e.anime.title}</p>
              <p className="text-xs text-muted mt-1">
                {e.status === "watching" ? `Episode ${e.progress}${e.anime.episodes ? ` / ${e.anime.episodes}` : ""}` : e.status.replace(/_/g, " ")}
              </p>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
