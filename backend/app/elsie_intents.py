"""How Elsie understands a message: which anime it names and what it asks for."""
import re
from difflib import SequenceMatcher
from typing import Iterable, List, Optional, Tuple

from . import models

# Checked from top to bottom; the first match wins.
INTENT_PHRASES = [
    ("recommend", ["recommend", "recommendation", "recommendations", "suggest", "suggestion", "suggestions",
                   "what should i watch", "what to watch", "something to watch", "similar to",
                   "anime like", "something like", "shows like"]),
    ("stats", ["favorite genre", "favourite genre", "top genre", "how many anime", "stats", "statistics",
               "how much have i watched"]),
    ("notes", ["note", "notes", "i wrote", "wrote about"]),
    ("reflection", ["reflection", "reflections", "did i learn", "my thoughts", "lesson", "lessons"]),
    ("ratings", ["rating", "ratings", "rate", "rated", "stars", "my score"]),
    ("favorites", ["favorite", "favorites", "favourite", "favourites"]),
    ("progress", ["progress", "did i stop", "what episode", "which episode", "next episode", "left off",
                  "episodes left", "am i on", "am i watching", "currently watching", "continue watching"]),
    ("watchlist", ["watchlist", "watch list", "plan to watch", "planned", "planning to watch"]),
    ("completed", ["completed", "finished", "finish"]),
    ("on_hold", ["on hold", "paused"]),
    ("dropped", ["dropped"]),
    ("library", ["my library", "my list", "my shelf", "watch history", "my history"]),
    ("spoiler", ["ending", "finale", "dies", "death", "who wins", "last episode", "spoiler", "spoilers"]),
]
SMALL_TALK = [
    ("help", ["help", "what can you do", "how do you work", "who are you"]),
    ("thanks", ["thanks", "thank you"]),
    ("greeting", ["hi", "hello", "hey", "good morning", "good evening"]),
]
MOOD_GENRES = {
    "funny": "Comedy", "uplifting": "Comedy", "romantic": "Romance", "love story": "Romance",
    "sad": "Drama", "cry": "Drama", "emotional": "Drama", "intense": "Thriller", "dark": "Thriller",
    "mind bending": "Psychological", "to think about": "Psychological", "magic": "Fantasy",
    "detective": "Mystery", "fights": "Action", "science fiction": "Sci-Fi",
}
REFERENCES = ["it", "its", "that", "this", "that one", "this one"]
MIN_FUZZY_LENGTH = 5
FUZZY_MATCH = 0.85


def normalize(text: str) -> str:
    """Lowercase words separated by single spaces: "Steins;Gate" -> "steins gate"."""
    return " ".join(re.findall(r"\w+", text.lower()))


def has_phrase(text: str, phrases: Iterable[str]) -> bool:
    return any(f" {phrase} " in f" {text} " for phrase in phrases)


def _named_titles(text: str, catalog: List[models.Anime]) -> List[models.Anime]:
    named = [anime for anime in catalog if normalize(anime.title) and has_phrase(text, [normalize(anime.title)])]
    # Drop a title that is only part of a longer one, such as a sequel's.
    return [
        anime for anime in named
        if not any(
            other is not anime and has_phrase(normalize(other.title), [normalize(anime.title)])
            and normalize(other.title) != normalize(anime.title)
            for other in named
        )
    ]


def find_anime(text: str, catalog: List[models.Anime]) -> Tuple[Optional[models.Anime], str]:
    """Return the anime named in normalized text, and the text without its title."""
    named = _named_titles(text, catalog)
    if named:
        anime = max(named, key=lambda item: len(item.title))
        return anime, normalize(f" {text} ".replace(f" {normalize(anime.title)} ", "  "))

    words = text.split()
    best, best_score, best_window = None, FUZZY_MATCH, ""
    for anime in catalog:
        title = normalize(anime.title)
        if len(title) < MIN_FUZZY_LENGTH:
            continue
        size = len(title.split())
        for start in range(len(words) - size + 1):
            window = " ".join(words[start:start + size])
            score = SequenceMatcher(None, window, title).ratio()
            if score >= best_score and window[0] == title[0]:
                best, best_score, best_window = anime, score, window
    if best is None:
        return None, text
    return best, normalize(f" {text} ".replace(f" {best_window} ", "  "))


def find_recent_anime(history: List[str], catalog: List[models.Anime]) -> Optional[models.Anime]:
    """The anime "it" refers to: the last message that names any, if it names just one."""
    for message in reversed(history):
        named = _named_titles(normalize(message), catalog)
        if named:
            return named[0] if len(named) == 1 else None
    return None


def find_genres(text: str, genres: List[models.Genre]) -> List[str]:
    names = {genre.name for genre in genres}
    found = [name for name in sorted(names) if has_phrase(text, [normalize(name)])]
    # Kept even if the catalog lacks the genre, so Elsie can say so.
    moods = [genre for mood, genre in MOOD_GENRES.items() if has_phrase(text, [mood])]
    return list(dict.fromkeys(found + moods))


def detect_intent(text: str, anime: Optional[models.Anime], genres: List[str]) -> str:
    """Classify normalized text that no longer contains the anime's title."""
    for intent, phrases in INTENT_PHRASES:
        if has_phrase(text, phrases):
            return intent
    if anime:
        return "info"
    if genres:
        return "browse"
    for intent, phrases in SMALL_TALK:
        if has_phrase(text, phrases):
            return intent
    return "unknown"
