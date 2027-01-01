"""Elsie's answers from the catalog and the user's own records.

Each function returns (reply_text, source_type).
"""
from collections import Counter
from typing import List, Optional, Tuple

from . import models
from .elsie_intents import has_phrase
from .recommendation_engine import explain_progress, recommend_for_user

Reply = Tuple[str, str]

MAX_LISTED = 10
SHORT_SERIES = 26
SHELVES = {
    "completed": (models.LibraryStatus.completed, "You've completed"),
    "on_hold": (models.LibraryStatus.on_hold, "On hold"),
    "dropped": (models.LibraryStatus.dropped, "You dropped"),
}
HELP = (
    "I answer from your AniSense records and the catalog. Try asking:\n"
    "- Where did I stop watching Steins;Gate?\n"
    "- Recommend something short and emotional\n"
    "- Show my notes on Naruto\n"
    "- What have I completed?\n"
    "- What is my favorite genre?\n"
    "- Tell me about Mushishi"
)
SMALL_TALK = {
    "help": HELP,
    "greeting": "Hi! Ask me what to watch next, or about your progress, notes and ratings.",
    "thanks": "You're welcome. Enjoy your next episode!",
}


def bullets(lines: List[str]) -> str:
    text = "\n".join(f"- {line}" for line in lines[:MAX_LISTED])
    extra = len(lines) - MAX_LISTED
    return f"{text}\n…and {extra} more" if extra > 0 else text


def _mine(db, user: models.User, model, anime: Optional[models.Anime] = None, **options) -> list:
    filters = {"user_id": user.id}
    if anime:
        filters["anime_id"] = anime.id
    return [item for item in db.list(model, filters=filters, **options) if item.anime]


def recommend(db, user, text: str, anime, genres: List[str]) -> Reply:
    picks = recommend_for_user(db, user, limit=50)
    if not picks:
        return "Everything in the catalog is already in your library.", "ELSIE_SYNTHESIS"

    wanted = []
    if genres:
        picks = [pick for pick in picks if {g.name for g in pick["anime"].genres} & set(genres)]
        wanted.append(" or ".join(genres))
    if anime:
        liked = {genre.name for genre in anime.genres}
        shared = {pick["anime"].id: liked & {g.name for g in pick["anime"].genres} for pick in picks}
        picks = [pick for pick in picks if shared[pick["anime"].id] and pick["anime"].id != anime.id]
        picks.sort(key=lambda pick: len(shared[pick["anime"].id]), reverse=True)
        wanted.append(f"similar to {anime.title}")
    if has_phrase(text, ["short"]):
        picks = [pick for pick in picks if pick["anime"].episodes and pick["anime"].episodes <= SHORT_SERIES]
        wanted.append(f"up to {SHORT_SERIES} episodes")
    elif has_phrase(text, ["long"]):
        picks = [pick for pick in picks if pick["anime"].episodes and pick["anime"].episodes > SHORT_SERIES]
        wanted.append(f"more than {SHORT_SERIES} episodes")

    if not picks:
        return f"I found nothing new in the catalog for: {', '.join(wanted)}.", "ELSIE_SYNTHESIS"
    if anime:
        lines = [f"{p['anime'].title}: also {', '.join(sorted(shared[p['anime'].id]))}" for p in picks[:3]]
    else:
        lines = [f"{p['anime'].title}: {p['reason']}" for p in picks[:3]]
    heading = f"Here's what I'd suggest ({', '.join(wanted)}):" if wanted else "Here's what I'd suggest:"
    return f"{heading}\n{bullets(lines)}", "ELSIE_SYNTHESIS"


def notes(db, user, anime) -> Reply:
    found = _mine(db, user, models.EpisodeNote, anime, order_by="episode_number")
    if anime:
        if not found:
            return f"You haven't written any episode notes for {anime.title} yet.", "USER_RECORD"
        lines = [f"Ep {n.episode_number} ({n.note_type.value}): {n.content}" for n in found]
        return f"Your notes on {anime.title}:\n{bullets(lines)}", "USER_RECORD"
    if not found:
        return "You haven't written any episode notes yet.", "USER_RECORD"
    counts = Counter(n.anime.title for n in found)
    lines = [f"{title}: {count}" for title, count in counts.most_common()]
    return f"You have notes on these. Which would you like to see?\n{bullets(lines)}", "USER_RECORD"


def reflection(db, user, anime) -> Reply:
    found = _mine(db, user, models.AnimeReflection, anime)
    if not found:
        about = f" for {anime.title}" if anime else ""
        return f"You haven't written a reflection{about} yet.", "USER_RECORD"
    if not anime:
        return f"You've reflected on:\n{bullets([r.anime.title for r in found])}", "USER_RECORD"
    entry = found[0]
    parts = [
        ("What you learned", entry.lessons_learned),
        ("Your thoughts", entry.personal_thoughts),
        ("Favorite character", entry.favorite_character),
        ("Favorite moment", entry.favorite_moment),
    ]
    lines = [f"{label}: {value}" for label, value in parts if value]
    return f"Your reflection on {anime.title}:\n{bullets(lines) or '(no text yet)'}", "USER_RECORD"


def ratings(db, user, anime) -> Reply:
    found = _mine(db, user, models.Rating, anime, order_by="rating", descending=True)
    if anime:
        if not found:
            return f"You haven't rated {anime.title} yet.", "USER_RECORD"
        return f"You rated {anime.title} {found[0].rating} out of 5.", "USER_RECORD"
    if not found:
        return "You haven't rated anything yet.", "USER_RECORD"
    lines = [f"{r.anime.title}: {r.rating} out of 5" for r in found]
    return f"Your ratings, highest first:\n{bullets(lines)}", "USER_RECORD"


def favorites(db, user, anime) -> Reply:
    found = _mine(db, user, models.Favorite, anime)
    if anime:
        state = "is" if found else "isn't"
        return f"{anime.title} {state} in your favorites.", "USER_RECORD"
    if not found:
        return "You haven't added any favorites yet.", "USER_RECORD"
    return f"Your favorites:\n{bullets([f.anime.title for f in found])}", "USER_RECORD"


def entry_status(db, user, anime) -> Reply:
    """Where the user is with one anime."""
    found = _mine(db, user, models.UserAnime, anime)
    if not found:
        return f"{anime.title} isn't in your library yet.", "USER_RECORD"
    entry = found[0]
    if entry.status == models.LibraryStatus.completed:
        return f"You've completed {anime.title}.", "USER_RECORD"
    if entry.status == models.LibraryStatus.plan_to_watch:
        return f"{anime.title} is on your plan-to-watch shelf.", "USER_RECORD"
    reply = explain_progress(entry)
    if entry.status != models.LibraryStatus.watching:
        reply += f" It's marked as {entry.status.value.replace('_', ' ')}."
    elif anime.episodes and anime.episodes > entry.progress:
        reply += f" {anime.episodes - entry.progress} to go."
    return reply, "USER_RECORD"


def progress(db, user, anime) -> Reply:
    if anime:
        return entry_status(db, user, anime)
    watching = [e for e in _mine(db, user, models.UserAnime) if e.status == models.LibraryStatus.watching]
    if not watching:
        return "You're not watching anything right now.", "USER_RECORD"
    return f"You're watching:\n{bullets([_position(e) for e in watching])}", "USER_RECORD"


def _position(entry: models.UserAnime) -> str:
    total = f" of {entry.anime.episodes}" if entry.anime.episodes else ""
    return f"{entry.anime.title}: episode {entry.progress}{total}"


def watchlist(db, user, anime) -> Reply:
    planned = [e for e in _mine(db, user, models.UserAnime) if e.status == models.LibraryStatus.plan_to_watch]
    titles = list(dict.fromkeys(e.anime.title for e in _mine(db, user, models.Watchlist) + planned))
    if anime:
        if anime.title in titles:
            return f"{anime.title} is already on your watchlist.", "USER_RECORD"
        return (f"{anime.title} isn't on your watchlist. To add it, open its page and choose Plan to watch.",
                "USER_RECORD")
    if not titles:
        return "Your watchlist is empty.", "USER_RECORD"
    return f"On your watchlist:\n{bullets(titles)}", "USER_RECORD"


def shelf(db, user, anime, name: str) -> Reply:
    if anime:
        return entry_status(db, user, anime)
    status, heading = SHELVES[name]
    titles = [e.anime.title for e in _mine(db, user, models.UserAnime) if e.status == status]
    if not titles:
        return f"Nothing in your library is marked as {status.value.replace('_', ' ')}.", "USER_RECORD"
    return f"{heading}:\n{bullets(titles)}", "USER_RECORD"


def library(db, user, anime) -> Reply:
    if anime:
        return entry_status(db, user, anime)
    counts = Counter(e.status.value.replace("_", " ") for e in _mine(db, user, models.UserAnime))
    if not counts:
        return "Your library is empty. Add something from Discover.", "USER_RECORD"
    return f"Your library:\n{bullets([f'{name}: {count}' for name, count in counts.most_common()])}", "USER_RECORD"


def stats(db, user) -> Reply:
    entries = _mine(db, user, models.UserAnime)
    if not entries:
        return "Your library is empty, so there's nothing to count yet.", "USER_RECORD"
    completed = sum(e.status == models.LibraryStatus.completed for e in entries)
    lines = [
        f"In your library: {len(entries)}",
        f"Completed: {completed}",
        f"Episodes watched: {sum(_episodes_watched(e) for e in entries)}",
    ]
    started = [e for e in entries if e.status != models.LibraryStatus.plan_to_watch]
    genres = Counter(genre.name for e in started for genre in e.anime.genres)
    if genres:
        most = max(genres.values())
        lines.append(f"Most watched genre: {', '.join(sorted(g for g, n in genres.items() if n == most))}")
    scores = [r.rating for r in _mine(db, user, models.Rating)]
    if scores:
        lines.append(f"Average rating: {sum(scores) / len(scores):.1f} out of 5")
    return f"Your numbers so far:\n{bullets(lines)}", "USER_RECORD"


def _episodes_watched(entry: models.UserAnime) -> int:
    # Marking a series completed does not move its episode counter.
    if entry.status == models.LibraryStatus.completed and entry.anime.episodes:
        return entry.anime.episodes
    return entry.progress


def info(anime: models.Anime) -> Reply:
    facts = [
        str(anime.release_year) if anime.release_year else "",
        anime.studio or "",
        f"{anime.episodes} episodes" if anime.episodes else "",
        anime.status or "",
        ", ".join(genre.name for genre in anime.genres),
    ]
    details = " · ".join(fact for fact in facts if fact)
    return "\n".join(part for part in (anime.title, details, anime.description) if part), "FACT"


def browse(catalog: List[models.Anime], genres: List[str]) -> Reply:
    titles = [a.title for a in catalog if {g.name for g in a.genres} & set(genres)]
    label = " or ".join(genres)
    if not titles:
        return f"There's no {label} anime in the catalog yet.", "FACT"
    return f"{label} in the catalog:\n{bullets(sorted(titles))}", "FACT"
