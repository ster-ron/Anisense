import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import client from "../api/client";

export default function Journal() {
  const [entries, setEntries] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    client.get("/journal").then((res) => setEntries(res.data)).finally(() => setLoading(false));
  }, []);

  return (
    <div className="max-w-2xl">
      <h1 className="font-display text-3xl mb-1">Journal</h1>
      <p className="text-muted mb-6">Your completed anime, and what they left you with.</p>

      {loading ? (
        <p className="text-muted text-sm">Loading…</p>
      ) : entries.length === 0 ? (
        <p className="text-sm text-muted">Finish something and mark it complete to start your journal.</p>
      ) : (
        <div className="space-y-4">
          {entries.map((e) => (
            <Link
              to={`/anime/${e.anime_id}`}
              key={e.anime_id}
              className="block border border-line rounded-sm p-4 hover:border-jade"
            >
              <div className="flex items-baseline justify-between">
                <p className="font-medium">{e.anime_title}</p>
                {e.rating && <span className="text-lantern text-sm">{"★".repeat(e.rating)}</span>}
              </div>
              {e.completed_at && (
                <p className="text-xs text-muted mt-0.5">
                  Completed {new Date(e.completed_at).toLocaleDateString()}
                </p>
              )}
              {e.lessons_learned && (
                <p className="text-sm mt-2 italic text-ink/80">"{e.lessons_learned}"</p>
              )}
              <p className="text-xs text-muted mt-2">{e.episode_note_count} episode note{e.episode_note_count === 1 ? "" : "s"}</p>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
