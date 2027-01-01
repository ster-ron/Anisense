// Demo-mode Elsie. Follows the same rules as backend/app/elsie_intents.py and
// elsie_replies.py, so keep their phrases in step.

const INTENT_PHRASES = [
  ["recommend", ["recommend", "recommendation", "recommendations", "suggest", "suggestion", "suggestions",
    "what should i watch", "what to watch", "something to watch", "similar to", "anime like", "something like", "shows like"]],
  ["stats", ["favorite genre", "favourite genre", "top genre", "how many anime", "stats", "statistics", "how much have i watched"]],
  ["notes", ["note", "notes", "i wrote", "wrote about"]],
  ["reflection", ["reflection", "reflections", "did i learn", "my thoughts", "lesson", "lessons"]],
  ["ratings", ["rating", "ratings", "rate", "rated", "stars", "my score"]],
  ["favorites", ["favorite", "favorites", "favourite", "favourites"]],
  ["progress", ["progress", "did i stop", "what episode", "which episode", "next episode", "left off",
    "episodes left", "am i on", "am i watching", "currently watching", "continue watching"]],
  ["watchlist", ["watchlist", "watch list", "plan to watch", "planned", "planning to watch"]],
  ["completed", ["completed", "finished", "finish"]],
  ["on_hold", ["on hold", "paused"]],
  ["dropped", ["dropped"]],
  ["library", ["my library", "my list", "my shelf", "watch history", "my history"]],
  ["spoiler", ["ending", "finale", "dies", "death", "who wins", "last episode", "spoiler", "spoilers"]],
];
const SMALL_TALK = [
  ["help", ["help", "what can you do", "how do you work", "who are you"]],
  ["thanks", ["thanks", "thank you"]],
  ["greeting", ["hi", "hello", "hey", "good morning", "good evening"]],
];
const MOOD_GENRES = {
  funny: "Comedy", uplifting: "Comedy", romantic: "Romance", "love story": "Romance", sad: "Drama", cry: "Drama",
  emotional: "Drama", intense: "Thriller", dark: "Thriller", "mind bending": "Psychological",
  "to think about": "Psychological", magic: "Fantasy", detective: "Mystery", fights: "Action",
  "science fiction": "Sci-Fi",
};
const REFERENCES = ["it", "its", "that", "this"];
const SHELVES = { completed: "You've completed", on_hold: "On hold", dropped: "You dropped" };
const SHORT_SERIES = 26;
const HELP = `I answer from your AniSense records and the catalog. Try asking:
- Where did I stop watching Steins;Gate?
- Recommend something short and emotional
- Show my notes on Naruto
- What have I completed?
- What is my favorite genre?
- Tell me about Mushishi`;

const normalize = (text) => (text.toLowerCase().match(/[\p{L}\p{N}_]+/gu) || []).join(" ");
const hasPhrase = (text, phrases) => phrases.some((phrase) => ` ${text} `.includes(` ${phrase} `));
const bullets = (lines) => lines.map((line) => `- ${line}`).join("\n");
const words = (status) => status.replace(/_/g, " ");
const genreNames = (item) => item.genres.map((genre) => genre.name);

function editDistance(a, b) {
  let row = Array.from({ length: b.length + 1 }, (_, i) => i);
  for (let i = 1; i <= a.length; i += 1) {
    const next = [i];
    for (let j = 1; j <= b.length; j += 1) {
      next[j] = Math.min(next[j - 1] + 1, row[j] + 1, row[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    }
    row = next;
  }
  return row[b.length];
}

function namedTitles(text, catalog) {
  return catalog.filter((item) => hasPhrase(text, [normalize(item.title)]));
}

function findAnime(text, catalog) {
  const without = (phrase) => normalize(` ${text} `.replace(` ${phrase} `, "  "));
  const named = namedTitles(text, catalog).sort((a, b) => b.title.length - a.title.length)[0];
  if (named) return [named, without(normalize(named.title))];

  const tokens = text.split(" ");
  for (const item of catalog) {
    const title = normalize(item.title);
    const size = title.split(" ").length;
    for (let start = 0; title.length >= 5 && start + size <= tokens.length; start += 1) {
      const phrase = tokens.slice(start, start + size).join(" ");
      const similar = 1 - editDistance(phrase, title) / Math.max(phrase.length, title.length);
      if (similar >= 0.8 && phrase[0] === title[0]) return [item, without(phrase)];
    }
  }
  return [null, text];
}

function findRecentAnime(history, catalog) {
  for (const message of [...history].reverse()) {
    const named = namedTitles(normalize(message), catalog);
    if (named.length) return named.length === 1 ? named[0] : null;
  }
  return null;
}

function findGenres(text, catalog) {
  const names = [...new Set(catalog.flatMap(genreNames))];
  const moods = Object.keys(MOOD_GENRES).filter((mood) => hasPhrase(text, [mood])).map((mood) => MOOD_GENRES[mood]);
  // Moods are kept even if the catalog lacks the genre, so Elsie can say so.
  return [...new Set([...names.filter((name) => hasPhrase(text, [normalize(name)])), ...moods])];
}

function detectIntent(text, item, genres) {
  const match = (table) => table.find(([, phrases]) => hasPhrase(text, phrases))?.[0];
  return match(INTENT_PHRASES) || (item && "info") || (genres.length && "browse") || match(SMALL_TALK) || "unknown";
}

function recommend(text, item, genres, data) {
  const inLibrary = new Set(data.library.map((entry) => entry.anime_id));
  const reasons = new Map(data.recommendations.map((rec) => [rec.anime_id, rec.reason]));
  const wanted = [];
  let picks = data.anime.filter((candidate) => !inLibrary.has(candidate.id));
  const shared = (candidate) => genreNames(candidate).filter((name) => genreNames(item).includes(name));

  if (genres.length) {
    picks = picks.filter((candidate) => genreNames(candidate).some((name) => genres.includes(name)));
    wanted.push(genres.join(" or "));
  }
  if (item) {
    picks = picks.filter((candidate) => candidate.id !== item.id && shared(candidate).length)
      .sort((a, b) => shared(b).length - shared(a).length);
    wanted.push(`similar to ${item.title}`);
  } else {
    const order = data.recommendations.map((rec) => rec.anime_id);
    const rank = (candidate) => (order.includes(candidate.id) ? order.indexOf(candidate.id) : order.length);
    picks.sort((a, b) => rank(a) - rank(b));
  }
  if (hasPhrase(text, ["short"])) {
    picks = picks.filter((candidate) => candidate.episodes <= SHORT_SERIES);
    wanted.push(`up to ${SHORT_SERIES} episodes`);
  } else if (hasPhrase(text, ["long"])) {
    picks = picks.filter((candidate) => candidate.episodes > SHORT_SERIES);
    wanted.push(`more than ${SHORT_SERIES} episodes`);
  }
  if (!picks.length) return `I found nothing new in the catalog for: ${wanted.join(", ")}.`;
  const lines = picks.slice(0, 3).map((candidate) => `${candidate.title}: ${
    item ? `also ${shared(candidate).join(", ")}` : reasons.get(candidate.id) || candidate.description}`);
  return `Here's what I'd suggest${wanted.length ? ` (${wanted.join(", ")})` : ""}:\n${bullets(lines)}`;
}

function entryStatus(item, library) {
  const entry = library.find((candidate) => candidate.anime_id === item.id);
  if (!entry) return `${item.title} isn't in your library yet.`;
  if (entry.status === "completed") return `You've completed ${item.title}.`;
  if (entry.status === "plan_to_watch") return `${item.title} is on your plan-to-watch shelf.`;
  const position = `You're on episode ${entry.progress} of ${item.episodes} in ${item.title}.`;
  return entry.status === "watching"
    ? `${position} ${item.episodes - entry.progress} to go.`
    : `${position} It's marked as ${words(entry.status)}.`;
}

function stats({ library, ratings }) {
  const done = library.filter((entry) => entry.status === "completed");
  const episodes = library.reduce(
    (sum, entry) => sum + (entry.status === "completed" ? entry.anime.episodes : entry.progress), 0);
  const counts = {};
  library.filter((entry) => entry.status !== "plan_to_watch")
    .flatMap((entry) => genreNames(entry.anime))
    .forEach((name) => { counts[name] = (counts[name] || 0) + 1; });
  const most = Math.max(0, ...Object.values(counts));
  const lines = [`In your library: ${library.length}`, `Completed: ${done.length}`, `Episodes watched: ${episodes}`];
  if (most) lines.push(`Most watched genre: ${Object.keys(counts).filter((name) => counts[name] === most).sort().join(", ")}`);
  if (ratings.length) {
    const average = ratings.reduce((sum, entry) => sum + entry.rating, 0) / ratings.length;
    lines.push(`Average rating: ${average.toFixed(1)} out of 5`);
  }
  return `Your numbers so far:\n${bullets(lines)}`;
}

function notes(item, data) {
  const title = (id) => data.anime.find((candidate) => candidate.id === id).title;
  if (!item) {
    const titles = [...new Set(data.notes.map((note) => title(note.anime_id)))];
    return titles.length
      ? `You have notes on these. Which would you like to see?\n${bullets(titles)}`
      : "You haven't written any episode notes yet.";
  }
  const found = data.notes.filter((note) => note.anime_id === item.id).sort((a, b) => a.episode_number - b.episode_number);
  return found.length
    ? `Your notes on ${item.title}:\n${bullets(found.map((n) => `Ep ${n.episode_number} (${n.note_type}): ${n.content}`))}`
    : `You haven't written any episode notes for ${item.title} yet.`;
}

function reflection(item, data) {
  if (!item) {
    const titles = data.reflections.map((entry) => data.anime.find((candidate) => candidate.id === entry.anime_id).title);
    return titles.length ? `You've reflected on:\n${bullets(titles)}` : "You haven't written a reflection yet.";
  }
  const entry = data.reflections.find((candidate) => candidate.anime_id === item.id);
  if (!entry) return `You haven't written a reflection for ${item.title} yet.`;
  const lines = [
    ["What you learned", entry.lessons_learned],
    ["Your thoughts", entry.personal_thoughts],
    ["Favorite character", entry.favorite_character],
    ["Favorite moment", entry.favorite_moment],
  ].filter(([, value]) => value).map(([label, value]) => `${label}: ${value}`);
  return `Your reflection on ${item.title}:\n${bullets(lines) || "(no text yet)"}`;
}

function ratings(item, data) {
  if (item) {
    const entry = data.ratings.find((candidate) => candidate.anime_id === item.id);
    return entry ? `You rated ${item.title} ${entry.rating} out of 5.` : `You haven't rated ${item.title} yet.`;
  }
  const lines = [...data.ratings].sort((a, b) => b.rating - a.rating)
    .map((entry) => `${data.anime.find((candidate) => candidate.id === entry.anime_id).title}: ${entry.rating} out of 5`);
  return lines.length ? `Your ratings, highest first:\n${bullets(lines)}` : "You haven't rated anything yet.";
}

function shelf(status, item, library, heading, empty) {
  if (item) return entryStatus(item, library);
  const titles = library.filter((entry) => entry.status === status).map((entry) => (
    status === "watching" ? `${entry.anime.title}: episode ${entry.progress} of ${entry.anime.episodes}` : entry.anime.title));
  return titles.length ? `${heading}:\n${bullets(titles)}` : empty;
}

function info(item) {
  const details = [item.release_year, item.studio, `${item.episodes} episodes`, item.status, genreNames(item).join(", ")];
  return `${item.title}\n${details.join(" · ")}\n${item.description}`;
}

/** Returns { reply, source_type }. `data` holds the demo records, `history` earlier messages. */
export default function demoElsie(message, history, data) {
  let [item, text] = findAnime(normalize(message), data.anime);
  const genres = findGenres(text, data.anime);
  if (!item && hasPhrase(text, REFERENCES)) item = findRecentAnime(history, data.anime);

  const { library } = data;
  const mine = (reply) => ({ reply, source_type: "USER_RECORD" });
  const fact = (reply) => ({ reply, source_type: "FACT" });
  const elsie = (reply) => ({ reply, source_type: "ELSIE_SYNTHESIS" });
  const intent = detectIntent(text, item, genres);

  switch (intent) {
    case "recommend": return elsie(recommend(text, item, genres, data));
    case "stats": return mine(stats(data));
    case "notes": return mine(notes(item, data));
    case "reflection": return mine(reflection(item, data));
    case "ratings": return mine(ratings(item, data));
    case "favorites": return mine("The demo has no favorites saved.");
    case "progress": return mine(shelf("watching", item, library, "You're watching", "You're not watching anything right now."));
    case "watchlist":
      if (item && !library.some((entry) => entry.anime_id === item.id && entry.status === "plan_to_watch")) {
        return mine(`${item.title} isn't on your watchlist. To add it, open its page and choose Plan to watch.`);
      }
      return mine(shelf("plan_to_watch", item, library, "On your watchlist", "Your watchlist is empty."));
    case "completed":
    case "on_hold":
    case "dropped":
      return mine(shelf(intent, item, library, SHELVES[intent], `Nothing in your library is marked as ${words(intent)}.`));
    case "library":
      return mine(item ? entryStatus(item, library)
        : `Your library:\n${bullets(library.map((entry) => `${entry.anime.title}: ${words(entry.status)}`))}`);
    case "spoiler": return elsie("I can't tell you how a story ends. I only know the catalog and your own records.");
    case "info": return fact(info(item));
    case "browse": {
      const titles = data.anime.filter((entry) => genreNames(entry).some((name) => genres.includes(name)))
        .map((entry) => entry.title).sort();
      const label = genres.join(" or ");
      return fact(titles.length ? `${label} in the catalog:\n${bullets(titles)}` : `There's no ${label} anime in the catalog yet.`);
    }
    case "help": return elsie(HELP);
    case "thanks": return elsie("You're welcome. Enjoy your next episode!");
    case "greeting": return elsie("Hi! Ask me what to watch next, or about your progress, notes and ratings.");
    default: return elsie(`I didn't catch that. ${HELP}`);
  }
}
