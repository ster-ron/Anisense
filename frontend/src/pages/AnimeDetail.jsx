import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import client from "../api/client";

const STATUSES = ["plan_to_watch", "watching", "completed", "on_hold", "dropped"];

export default function AnimeDetail() {
  const { id } = useParams();
  const [anime, setAnime] = useState(null);
  const [loadError, setLoadError] = useState("");
  const [libraryEntry, setLibraryEntry] = useState(null);
  const [rating, setRating] = useState(0);
  const [notes, setNotes] = useState([]);
  const [newNote, setNewNote] = useState("");
  const [newEpisode, setNewEpisode] = useState(1);
  const [reflection, setReflection] = useState(null);
  const [reflectionDraft, setReflectionDraft] = useState({ personal_thoughts: "", lessons_learned: "", favorite_character: "", favorite_moment: "" });

  const refresh = () => {
    client.get(`/anime/${id}`)
      .then((res) => setAnime(res.data))
      .catch((err) => setLoadError(
        err?.response?.status === 404 ? "We couldn't find that anime." : "Couldn't load this anime. Try again.",
      ));
    client.get("/library").then((res) => {
      const entry = res.data.find((e) => e.anime_id === Number(id));
      setLibraryEntry(entry || null);
    });
    client.get("/ratings").then((res) => {
      const r = res.data.find((r) => r.anime_id === Number(id));
      setRating(r ? r.rating : 0);
    });
    client.get("/episode-notes", { params: { anime_id: id } }).then((res) => setNotes(res.data));
    client.get("/reflections").then((res) => {
      const r = res.data.find((r) => r.anime_id === Number(id));
      setReflection(r || null);
      if (r) setReflectionDraft(r);
    });
  };

  useEffect(() => { refresh(); }, [id]);

  const setStatus = async (status) => {
    await client.post("/library", { anime_id: Number(id), status, progress: libraryEntry?.progress || 0 });
    refresh();
  };

  const updateProgress = async (delta) => {
    const newProgress = Math.max(0, (libraryEntry?.progress || 0) + delta);
    await client.patch("/progress", { anime_id: Number(id), progress: newProgress });
    refresh();
  };

  const rate = async (val) => {
    await client.post("/ratings", { anime_id: Number(id), rating: val });
    setRating(val);
  };

  const addNote = async () => {
    if (!newNote.trim()) return;
    await client.post("/episode-notes", { anime_id: Number(id), episode_number: Number(newEpisode), content: newNote, note_type: "general" });
    setNewNote("");
    refresh();
  };

  const saveReflection = async () => {
    await client.post("/reflections", { anime_id: Number(id), ...reflectionDraft });
    refresh();
  };

  if (!anime && loadError) return <p role="alert" className="text-muted">{loadError}</p>;
  if (!anime) return <p className="text-muted">Loading…</p>;

  return (
    <div className="anime-detail cinematic-page max-w-4xl">
      <header className="detail-hero mb-8">
        <div>
          <p className="hero-kicker mb-3">ANIME FILE · {anime.release_year}</p>
          <h1 className="detail-title">{anime.title}</h1>
          <p className="mt-3 text-sm uppercase tracking-[0.12em] text-muted">
            {anime.studio} · {anime.episodes ? `${anime.episodes} episodes` : "episode count unknown"}
          </p>
        </div>
      </header>
      <div className="mb-5 flex flex-wrap gap-2">
        {anime.genres.map((g) => (
          <span key={g.id} className="detail-tag">{g.name}</span>
        ))}
      </div>
      <p className="mb-8 max-w-2xl text-base leading-7 text-white/70">{anime.description}</p>

      <div className="detail-actions mb-8 flex flex-wrap gap-2">
        {STATUSES.map((s) => (
          <button
            key={s}
            onClick={() => setStatus(s)}
            className={`detail-status capitalize ${
              libraryEntry?.status === s ? "detail-status-active" : ""
            }`}
          >
            {s.replace(/_/g, " ")}
          </button>
        ))}
      </div>

      {libraryEntry && libraryEntry.status === "watching" && (
        <div className="progress-control mb-8">
          <button onClick={() => updateProgress(-1)}>−</button>
          <span>Episode {libraryEntry.progress}{anime.episodes ? ` / ${anime.episodes}` : ""}</span>
          <button onClick={() => updateProgress(1)}>+</button>
        </div>
      )}

      <div className="detail-panel mb-8">
        <p className="detail-label">Your rating</p>
        <div className="flex gap-1">
          {[1, 2, 3, 4, 5].map((v) => (
            <button key={v} onClick={() => rate(v)} className={`rating-star ${v <= rating ? "rating-star-active" : ""}`}>★</button>
          ))}
        </div>
      </div>

      <section className="mb-8">
        <h2 className="font-display text-lg mb-2">Episode notes</h2>
        <div className="space-y-2 mb-3">
          {notes.map((n) => (
            <div key={n.id} className="border border-line rounded-sm p-3 text-sm">
              <span className="text-xs text-muted">Ep {n.episode_number}</span>
              <p>{n.content}</p>
            </div>
          ))}
        </div>
        <div className="flex gap-2">
          <input
            type="number"
            min="1"
            value={newEpisode}
            onChange={(e) => setNewEpisode(e.target.value)}
            className="w-20 border border-line bg-transparent px-2 py-2 rounded-sm"
          />
          <input
            value={newNote}
            onChange={(e) => setNewNote(e.target.value)}
            placeholder="What stood out this episode?"
            className="flex-1 border border-line bg-transparent px-3 py-2 rounded-sm"
          />
          <button onClick={addNote} className="bg-jade text-paper px-4 rounded-sm text-sm">Add</button>
        </div>
      </section>

      <section>
        <h2 className="font-display text-lg mb-2">Reflection</h2>
        <textarea
          value={reflectionDraft.personal_thoughts || ""}
          onChange={(e) => setReflectionDraft({ ...reflectionDraft, personal_thoughts: e.target.value })}
          placeholder="Your overall thoughts…"
          className="w-full border border-line bg-transparent px-3 py-2 rounded-sm mb-2 text-sm"
          rows={3}
        />
        <textarea
          value={reflectionDraft.lessons_learned || ""}
          onChange={(e) => setReflectionDraft({ ...reflectionDraft, lessons_learned: e.target.value })}
          placeholder="Anything it taught you, or made you think about…"
          className="w-full border border-line bg-transparent px-3 py-2 rounded-sm mb-2 text-sm"
          rows={2}
        />
        <input
          value={reflectionDraft.favorite_character || ""}
          onChange={(e) => setReflectionDraft({ ...reflectionDraft, favorite_character: e.target.value })}
          placeholder="Favorite character"
          className="w-full border border-line bg-transparent px-3 py-2 rounded-sm mb-3 text-sm"
        />
        <button onClick={saveReflection} className="bg-jade text-paper px-4 py-2 rounded-sm text-sm">
          Save reflection
        </button>
      </section>
    </div>
  );
}
