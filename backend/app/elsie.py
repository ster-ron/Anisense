"""
Elsie — AniSense's assistant.

She works from rules, not a language model: find the anime a message names,
work out what it asks for (elsie_intents), then answer from the catalog and the
user's own records (elsie_replies).

Every reply carries a source_type (FACT, USER_RECORD, EXTERNAL_INTERPRETATION or
ELSIE_SYNTHESIS) so the frontend never shows outside information as the user's
own. Questions the rules can't answer go to `fetch_external_knowledge`, which
contacts an outside service only if ANTHROPIC_API_KEY is set.
"""
import os
from typing import List, Optional, Tuple

from . import elsie_replies as replies
from . import models
from .elsie_intents import (
    REFERENCES, detect_intent, find_anime, find_genres, find_recent_anime, has_phrase, normalize,
)

FROM_RECORDS = {
    "notes": replies.notes,
    "reflection": replies.reflection,
    "ratings": replies.ratings,
    "favorites": replies.favorites,
    "progress": replies.progress,
    "watchlist": replies.watchlist,
    "library": replies.library,
}


def fetch_external_knowledge(topic: str) -> Tuple[str, str]:
    """
    Optional external-knowledge hook. Returns (text, source_type).
    Without an API key nothing leaves the server, and Elsie says what she can
    answer instead of making something up.
    """
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return f"I didn't catch that. {replies.HELP}", "ELSIE_SYNTHESIS"
    try:
        import httpx
        resp = httpx.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": "claude-sonnet-4-6",
                "max_tokens": 400,
                "messages": [{"role": "user", "content": topic}],
            },
            timeout=20,
        )
        resp.raise_for_status()
        data = resp.json()
        text = "".join(b.get("text", "") for b in data.get("content", []))
        return text or "I couldn't find anything on that.", "EXTERNAL_INTERPRETATION"
    except Exception:
        return "I couldn't access external information right now, but I can still use your AniSense records.", "FACT"


def handle_message(
    db,
    user: models.User,
    message: str,
    spoilers_ok: bool = False,
    history: Optional[List[str]] = None,
) -> Tuple[str, str]:
    """Returns (reply_text, source_type). `history` holds earlier messages, oldest first."""
    catalog = db.list(models.Anime)
    anime, text = find_anime(normalize(message), catalog)
    genres = find_genres(text, db.list(models.Genre))
    if anime is None and has_phrase(text, REFERENCES):
        anime = find_recent_anime(history or [], catalog)

    intent = detect_intent(text, anime, genres)
    if intent in FROM_RECORDS:
        return FROM_RECORDS[intent](db, user, anime)
    if intent in replies.SHELVES:
        return replies.shelf(db, user, anime, intent)
    if intent in replies.SMALL_TALK:
        return replies.SMALL_TALK[intent], "ELSIE_SYNTHESIS"
    if intent == "recommend":
        return replies.recommend(db, user, text, anime, genres)
    if intent == "stats":
        return replies.stats(db, user)
    if intent == "info":
        return replies.info(anime)
    if intent == "browse":
        return replies.browse(catalog, genres)
    if intent == "spoiler":
        return _spoiler(message, spoilers_ok)
    return fetch_external_knowledge(message)


def _spoiler(message: str, spoilers_ok: bool) -> Tuple[str, str]:
    if not os.getenv("ANTHROPIC_API_KEY"):
        return ("I can't tell you how a story ends. I only know the catalog and your own records.",
                "ELSIE_SYNTHESIS")
    if not spoilers_ok:
        return "This answer contains major spoilers. Ask the same question again if you want it.", "FACT"
    return fetch_external_knowledge(message)
