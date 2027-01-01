const genres = {
  Action: 1,
  Adventure: 2,
  Drama: 3,
  Mystery: 4,
  Psychological: 5,
  Thriller: 6,
  Fantasy: 7,
  Romance: 8,
  "Sci-Fi": 9,
  Historical: 10,
  Comedy: 11,
};

const anime = [
  { id: 1, title: "Naruto", description: "A young ninja seeks recognition and dreams of becoming Hokage.", episodes: 220, status: "finished", release_year: 2002, studio: "Studio Pierrot", genres: ["Action", "Adventure", "Drama"] },
  { id: 2, title: "Death Note", description: "A student gains a notebook that can kill anyone whose name is written in it.", episodes: 37, status: "finished", release_year: 2006, studio: "Madhouse", genres: ["Mystery", "Psychological", "Thriller"] },
  { id: 3, title: "Attack on Titan", description: "Humanity fights for survival against man-eating giants.", episodes: 87, status: "finished", release_year: 2013, studio: "Wit Studio / MAPPA", genres: ["Action", "Drama", "Fantasy"] },
  { id: 4, title: "Demon Slayer", description: "A boy becomes a demon slayer to save his sister and avenge his family.", episodes: 55, status: "airing", release_year: 2019, studio: "ufotable", genres: ["Action", "Fantasy", "Drama"] },
  { id: 5, title: "Vinland Saga", description: "A young Viking seeks revenge amid war, then questions the meaning of violence.", episodes: 48, status: "airing", release_year: 2019, studio: "Wit Studio", genres: ["Action", "Drama", "Historical"] },
  { id: 6, title: "Your Lie in April", description: "A piano prodigy rediscovers music and life through a free-spirited violinist.", episodes: 22, status: "finished", release_year: 2014, studio: "A-1 Pictures", genres: ["Drama", "Romance", "Psychological"] },
  { id: 7, title: "Steins;Gate", description: "A self-proclaimed mad scientist discovers a way to send messages to the past.", episodes: 24, status: "finished", release_year: 2011, studio: "White Fox", genres: ["Sci-Fi", "Psychological", "Thriller"] },
  { id: 8, title: "Mushishi", description: "A wandering expert deals with supernatural creatures called Mushi.", episodes: 26, status: "finished", release_year: 2005, studio: "Artland", genres: ["Mystery", "Drama", "Fantasy"] },
].map((item) => ({
  ...item,
  cover_image: null,
  genres: item.genres.map((name) => ({ id: genres[name], name })),
}));

const library = [
  { id: 1, anime_id: 7, status: "watching", progress: 12, started_at: "2026-11-20T12:00:00", completed_at: null, updated_at: "2026-11-29T12:00:00", anime: anime[6] },
  { id: 2, anime_id: 4, status: "plan_to_watch", progress: 0, started_at: null, completed_at: null, updated_at: "2026-11-26T12:00:00", anime: anime[3] },
  { id: 3, anime_id: 6, status: "completed", progress: 22, started_at: "2026-10-10T12:00:00", completed_at: "2026-10-24T12:00:00", updated_at: "2026-10-24T12:00:00", anime: anime[5] },
];

const ratings = [{ id: 1, anime_id: 6, rating: 5, updated_at: "2026-10-24T12:00:00" }];
const notes = [{ id: 1, anime_id: 7, episode_number: 12, note_type: "general", content: "The time-loop reveal changed how I read the earlier episodes.", created_at: "2026-11-29T12:00:00" }];
const reflections = [{
  id: 1,
  anime_id: 6,
  personal_thoughts: "A gentle reminder to keep showing up for the things we love.",
  lessons_learned: "Even painful moments can help us notice what matters.",
  favorite_character: "Kaori Miyazono",
  favorite_moment: "",
  synopsis: "",
  visibility: "private",
  created_at: "2026-10-24T12:00:00",
}];

const recommendations = [
  { id: 1, anime_id: 8, anime: anime[7], reason: "A thoughtful, atmospheric story with the reflective tone you enjoy.", source: "demo", score: 0.94 },
  { id: 2, anime_id: 5, anime: anime[4], reason: "A character-driven journey that asks big questions about violence and purpose.", source: "demo", score: 0.9 },
  { id: 3, anime_id: 2, anime: anime[1], reason: "A tense psychological mystery for your next late-night watch.", source: "demo", score: 0.87 },
  { id: 4, anime_id: 3, anime: anime[2], reason: "High-stakes fantasy with an expansive story to get lost in.", source: "demo", score: 0.84 },
];

function buildJournal() {
  return library
    .filter((entry) => entry.status === "completed")
    .sort((a, b) => new Date(b.completed_at) - new Date(a.completed_at))
    .map((entry) => {
      const reflection = reflections.find((item) => item.anime_id === entry.anime_id);
      return {
        anime_id: entry.anime_id,
        anime_title: entry.anime.title,
        completed_at: entry.completed_at,
        rating: ratings.find((item) => item.anime_id === entry.anime_id)?.rating ?? null,
        episode_note_count: notes.filter((item) => item.anime_id === entry.anime_id).length,
        favorite_character: reflection?.favorite_character ?? null,
        favorite_moment: reflection?.favorite_moment ?? null,
        lessons_learned: reflection?.lessons_learned ?? null,
        has_reflection: Boolean(reflection),
      };
    });
}

function setEntryStatus(entry, status) {
  if (status === "completed" && entry.status !== "completed") entry.completed_at = new Date().toISOString();
  entry.status = status;
}

function parseBody(data) {
  if (typeof data !== "string") return data || {};
  try {
    return JSON.parse(data);
  } catch {
    return {};
  }
}

function findAnime(id) {
  return anime.find((item) => item.id === Number(id));
}

function routeRequest(config) {
  const url = new URL(config.url || "/", "http://anisense.demo");
  const method = (config.method || "get").toLowerCase();
  const path = url.pathname;
  const params = { ...Object.fromEntries(url.searchParams), ...(config.params || {}) };
  const body = parseBody(config.data);

  if (method === "get" && path === "/auth/me") return { id: 0, username: "Demo viewer", email: "demo@anisense.local", role: "user" };
  if (method === "get" && path === "/anime") {
    let results = anime.slice();
    if (params.q) results = results.filter((item) => item.title.toLowerCase().includes(String(params.q).toLowerCase()));
    if (params.genre) results = results.filter((item) => item.genres.some((genre) => genre.name.toLowerCase() === String(params.genre).toLowerCase()));
    if (params.year) results = results.filter((item) => item.release_year === Number(params.year));
    if (params.status) results = results.filter((item) => item.status === params.status);
    const offset = Number(params.offset || 0);
    const limit = Number(params.limit || 50);
    return results.sort((a, b) => a.title.localeCompare(b.title)).slice(offset, offset + limit);
  }
  if (method === "get" && path.startsWith("/anime/")) {
    const match = findAnime(path.split("/").pop());
    if (!match) throw Object.assign(new Error("Anime not found"), { response: { status: 404 } });
    return match;
  }
  if (method === "get" && path === "/library") {
    return library.filter((entry) => !params.status || entry.status === params.status);
  }
  if (method === "post" && path === "/library") {
    let entry = library.find((item) => item.anime_id === Number(body.anime_id));
    if (!entry) {
      entry = { id: Date.now(), anime_id: Number(body.anime_id), anime: findAnime(body.anime_id), progress: 0, started_at: null, completed_at: null, updated_at: new Date().toISOString() };
      library.push(entry);
    }
    setEntryStatus(entry, body.status);
    entry.progress = body.progress ?? entry.progress;
    entry.updated_at = new Date().toISOString();
    return entry;
  }
  if (method === "patch" && path === "/progress") {
    const entry = library.find((item) => item.anime_id === Number(body.anime_id));
    if (entry) {
      entry.progress = Number(body.progress);
      if (entry.anime?.episodes && entry.progress >= entry.anime.episodes) {
        entry.progress = entry.anime.episodes;
        setEntryStatus(entry, "completed");
      }
    }
    return entry || null;
  }
  if (method === "get" && path === "/recommendations") return recommendations.slice(0, Number(params.limit || 10));
  if (method === "get" && path === "/ratings") return ratings;
  if (method === "post" && path === "/ratings") {
    let rating = ratings.find((item) => item.anime_id === Number(body.anime_id));
    if (!rating) {
      rating = { id: Date.now(), anime_id: Number(body.anime_id) };
      ratings.push(rating);
    }
    Object.assign(rating, { rating: Number(body.rating), updated_at: new Date().toISOString() });
    return rating;
  }
  if (method === "get" && path === "/episode-notes") {
    return notes.filter((note) => !params.anime_id || note.anime_id === Number(params.anime_id));
  }
  if (method === "post" && path === "/episode-notes") {
    const note = { ...body, id: Date.now(), created_at: new Date().toISOString() };
    notes.push(note);
    return note;
  }
  if (method === "get" && path === "/reflections") return reflections;
  if (method === "post" && path === "/reflections") {
    let reflection = reflections.find((item) => item.anime_id === Number(body.anime_id));
    if (!reflection) {
      reflection = { id: Date.now(), anime_id: Number(body.anime_id), created_at: new Date().toISOString(), visibility: "private" };
      reflections.push(reflection);
    }
    Object.assign(reflection, body);
    return reflection;
  }
  if (method === "get" && path === "/journal") return buildJournal();
  if (method === "post" && path === "/preferences") return body;
  if (method === "post" && path === "/elsie/chat") {
    const message = String(body.message || "").toLowerCase();
    const reply = message.includes("watch") || message.includes("progress")
      ? "You’re on episode 12 of Steins;Gate. You also have Demon Slayer waiting on your plan-to-watch shelf."
      : message.includes("recommend")
        ? "Try Mushishi if you’re in the mood for something thoughtful and atmospheric. It’s waiting in your picks."
        : "I’m here to help you explore your anime journal. In this demo, I can show your progress and suggest a next watch.";
    return { conversation_id: 1, reply, source_type: message.includes("watch") || message.includes("progress") ? "USER_RECORD" : "ELSIE_SYNTHESIS" };
  }

  throw new Error(`Demo API route is not implemented: ${method.toUpperCase()} ${path}`);
}

export default async function demoAdapter(config) {
  return {
    data: structuredClone(routeRequest(config)), // fresh objects, so React sees changes
    status: 200,
    statusText: "OK",
    headers: {},
    config,
    request: null,
  };
}
