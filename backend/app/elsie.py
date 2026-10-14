"""
Elsie — AniSense's AI assistant layer.

Implements the architecture from the design doc:
  Intent Analysis -> Determine Required Information -> {User Records | External
  Knowledge} -> Reasoning/Synthesis -> Response

Every reply is tagged with a source_type so the frontend can visually
distinguish FACT / USER_RECORD / EXTERNAL_INTERPRETATION / ELSIE_SYNTHESIS,
per "Elsie Knowledge & Retrieval System" — this prevents external information
from ever being presented as if it were the user's own thought.

External knowledge retrieval is a pluggable hook (`fetch_external_knowledge`)
so you can wire in a real web-search/LLM call later without touching intent
routing. It only activates if ANTHROPIC_API_KEY is set; otherwise Elsie says
so plainly rather than fabricating an answer (see "Error Handling" in the doc).
"""
import os
import re
from typing import Tuple
from sqlalchemy.orm import Session

from . import models

SPOILER_KEYWORDS = ["ending", "finale", "dies", "death", "who wins", "last episode", "spoiler"]


def _detect_intent(message: str) -> str:
    m = message.lower()
    if any(w in m for w in ["recommend", "what should i watch", "suggest"]):
        return "recommend"
    if any(w in m for w in ["notes", "what i wrote", "wrote about"]):
        return "notes"
    if any(w in m for w in ["progress", "where did i stop", "what episode"]):
        return "progress"
    if any(w in m for w in ["reflection", "what did i learn", "my thoughts"]):
        return "reflection"
    if any(w in m for w in ["add to watchlist", "watchlist"]):
        return "watchlist"
    if any(w in m for w in SPOILER_KEYWORDS):
        return "spoiler_sensitive_external"
    return "external_general"


def _extract_anime_title(message: str, db: Session) -> models.Anime | None:
    titles = db.query(models.Anime.id, models.Anime.title).all()
    m = message.lower()
    for anime_id, title in titles:
        if title.lower() in m:
            return db.query(models.Anime).get(anime_id)
    return None


def fetch_external_knowledge(topic: str) -> Tuple[str, str]:
    """
    Pluggable external-knowledge hook (Domain B in the doc).
    Returns (text, source_type). Calls the Anthropic API if a key is
    configured; otherwise returns an honest 'unavailable' message instead
    of fabricating an answer.
    """
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return (
            "I couldn't access external information right now, but I can still use your AniSense records. "
            "(Set ANTHROPIC_API_KEY on the backend to enable external anime knowledge.)",
            "FACT",
        )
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


def handle_message(db: Session, user: models.User, message: str) -> Tuple[str, str]:
    """Returns (reply_text, source_type)."""
    intent = _detect_intent(message)
    anime = _extract_anime_title(message, db)

    if intent == "recommend":
        from .recommendation_engine import recommend_for_user
        recs = recommend_for_user(db, user, limit=3)
        if not recs:
            return ("You've already got entries for everything in the catalog right now — "
                    "add more anime to the database to get fresh picks.", "ELSIE_SYNTHESIS")
        lines = [f"- {r['anime'].title}: {r['reason']}" for r in recs]
        return ("Based on your ratings, favorites and completed anime, here's what I'd suggest:\n" + "\n".join(lines),
                "ELSIE_SYNTHESIS")

    if intent == "notes":
        if not anime:
            return ("Which anime's notes would you like to see? Try 'show me my notes on <title>'.", "ELSIE_SYNTHESIS")
        notes = (
            db.query(models.EpisodeNote)
            .filter(models.EpisodeNote.user_id == user.id, models.EpisodeNote.anime_id == anime.id)
            .order_by(models.EpisodeNote.episode_number)
            .all()
        )
        if not notes:
            return (f"You haven't written any episode notes for {anime.title} yet.", "USER_RECORD")
        lines = [f"- Ep {n.episode_number} ({n.note_type}): {n.content}" for n in notes]
        return (f"Here's everything you wrote about {anime.title}:\n" + "\n".join(lines), "USER_RECORD")

    if intent == "progress":
        if not anime:
            return ("Which anime? Try 'where did I stop watching <title>'.", "ELSIE_SYNTHESIS")
        ua = (
            db.query(models.UserAnime)
            .filter(models.UserAnime.user_id == user.id, models.UserAnime.anime_id == anime.id)
            .first()
        )
        if not ua:
            return (f"{anime.title} isn't in your library yet.", "USER_RECORD")
        from .recommendation_engine import explain_progress
        return (explain_progress(ua), "USER_RECORD")

    if intent == "reflection":
        if not anime:
            return ("Which anime's reflection would you like? Try 'what did I learn from <title>'.", "ELSIE_SYNTHESIS")
        r = (
            db.query(models.AnimeReflection)
            .filter(models.AnimeReflection.user_id == user.id, models.AnimeReflection.anime_id == anime.id)
            .first()
        )
        if not r:
            return (f"You haven't written a reflection for {anime.title} yet.", "USER_RECORD")
        return (f"From your reflection on {anime.title}: {r.lessons_learned or r.personal_thoughts or '(no text yet)'}",
                "USER_RECORD")

    if intent == "spoiler_sensitive_external":
        return (
            "This answer contains major spoilers. Would you like me to continue? "
            "(Reply with your question again and I'll answer — spoiler-level preferences are a planned feature.)",
            "FACT",
        )

    # external_general — Domain B
    text, source = fetch_external_knowledge(message)
    return text, source
