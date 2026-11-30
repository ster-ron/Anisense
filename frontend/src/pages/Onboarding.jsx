import { useState } from "react";
import { useNavigate } from "react-router-dom";
import client from "../api/client";

const GENRES = ["Action", "Romance", "Drama", "Comedy", "Sci-Fi", "Fantasy", "Psychological", "Mystery", "Thriller", "Historical"];
const MOODS = ["Something uplifting", "Something intense", "Something to cry to", "Something to think about"];

export default function Onboarding() {
  const nav = useNavigate();
  const [genres, setGenres] = useState([]);
  const [mood, setMood] = useState("");

  const toggleGenre = (g) =>
    setGenres((cur) => (cur.includes(g) ? cur.filter((x) => x !== g) : [...cur, g]));

  const finish = async () => {
    const payload = [
      ...genres.map((g) => ({ preference_type: "genre", preference_value: g, weight: 1.5 })),
      ...(mood ? [{ preference_type: "mood", preference_value: mood, weight: 1.0 }] : []),
    ];
    if (payload.length) await client.post("/preferences", payload);
    nav("/");
  };

  return (
    <div className="min-h-screen bg-ink flex items-center justify-center p-5">
      <div className="surface max-w-lg w-full rounded-[28px] p-7 sm:p-9">
        <p className="eyebrow mb-3">Set your compass</p>
        <h1 className="font-display text-3xl mb-2">A few things you like</h1>
        <p className="text-sm text-muted mb-6">
          This solves the cold-start problem — Elsie uses it for your first recommendations before you've rated anything.
        </p>

        <p className="text-sm mb-2">Genres</p>
        <div className="flex flex-wrap gap-2 mb-6">
          {GENRES.map((g) => (
            <button
              key={g}
              onClick={() => toggleGenre(g)}
              className={`px-3 py-1.5 rounded-full text-sm border ${
                genres.includes(g) ? "bg-jade text-paper border-jade" : "border-line text-ink/80"
              }`}
            >
              {g}
            </button>
          ))}
        </div>

        <p className="text-sm mb-2">Right now you're in the mood for…</p>
        <div className="flex flex-col gap-2 mb-8">
          {MOODS.map((m) => (
            <button
              key={m}
              onClick={() => setMood(m)}
              className={`text-left px-3 py-2 rounded-sm border text-sm ${
                mood === m ? "border-lantern bg-lantern/10" : "border-line"
              }`}
            >
              {m}
            </button>
          ))}
        </div>

        <button onClick={finish} className="w-full bg-jade text-paper py-2 rounded-sm hover:opacity-90">
          Start exploring
        </button>
        <button onClick={() => nav("/")} className="w-full text-xs text-muted mt-3">
          Skip for now
        </button>
      </div>
    </div>
  );
}
