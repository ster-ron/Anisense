"""
AniSense Recommendation Engine — Version 1 & 2 (per the roadmap: start with
rules + genre matching, then content-based similarity via TF-IDF/cosine).
This module is intentionally self-contained so later versions (collaborative
filtering, embeddings, hybrid scoring) can be swapped in without touching the
API layer — routers only ever call `recommend_for_user`.
"""
from collections import Counter
from typing import List, Dict, Any
from sqlalchemy.orm import Session

from . import models

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    HAS_SKLEARN = True
except ImportError:
    HAS_SKLEARN = False


def _genre_text(anime: models.Anime) -> str:
    return " ".join(g.name.lower().replace(" ", "_") for g in anime.genres) + " " + (anime.description or "")


def _user_genre_weights(db: Session, user_id: int) -> Counter:
    """Build a preference weight per genre from ratings, favorites, completed anime,
    watchlist, and explicit onboarding preferences — the signals listed in the doc."""
    weights = Counter()

    ratings = db.query(models.Rating).filter(models.Rating.user_id == user_id).all()
    for r in ratings:
        for g in r.anime.genres:
            weights[g.name] += (r.rating - 2.5)  # center around neutral

    favorites = db.query(models.Favorite).filter(models.Favorite.user_id == user_id).all()
    for f in favorites:
        for g in f.anime.genres:
            weights[g.name] += 2.0

    completed = (
        db.query(models.UserAnime)
        .filter(models.UserAnime.user_id == user_id, models.UserAnime.status == models.LibraryStatus.completed)
        .all()
    )
    for c in completed:
        for g in c.anime.genres:
            weights[g.name] += 0.5

    prefs = (
        db.query(models.UserPreference)
        .filter(models.UserPreference.user_id == user_id, models.UserPreference.preference_type == "genre")
        .all()
    )
    for p in prefs:
        weights[p.preference_value] += p.weight

    return weights


def recommend_for_user(db: Session, user: models.User, limit: int = 10) -> List[Dict[str, Any]]:
    seen_ids = {
        ua.anime_id for ua in db.query(models.UserAnime).filter(models.UserAnime.user_id == user.id).all()
    }
    candidates = db.query(models.Anime).filter(~models.Anime.id.in_(seen_ids) if seen_ids else True).all()

    if not candidates:
        return []

    weights = _user_genre_weights(db, user.id)

    # Cold start: no signal yet -> fall back to onboarding preferences only,
    # or a neutral popularity-agnostic list (per Beginner Onboarding / Cold Start Problem).
    if not weights:
        results = []
        for anime in candidates[:limit]:
            results.append({
                "anime": anime,
                "score": 0.0,
                "source": "rule_based",
                "reason": "You're just getting started, so here's a broad pick across genres. "
                          "Rate a few anime or complete onboarding to get personalized picks.",
            })
        return results

    top_genres = [g for g, _ in weights.most_common(5)]

    scored = []
    content_scores = {}
    if HAS_SKLEARN and len(candidates) > 1:
        texts = [_genre_text(a) for a in candidates]
        try:
            vec = TfidfVectorizer(stop_words="english")
            matrix = vec.fit_transform(texts)
            liked_idx = [i for i, a in enumerate(candidates) if any(g.name in top_genres for g in a.genres)]
            if liked_idx:
                sims = cosine_similarity(matrix, matrix[liked_idx]).mean(axis=1)
                content_scores = {candidates[i].id: float(sims[i]) for i in range(len(candidates))}
        except ValueError:
            content_scores = {}

    for anime in candidates:
        genre_score = sum(weights.get(g.name, 0) for g in anime.genres)
        sim_score = content_scores.get(anime.id, 0.0)
        total = genre_score + sim_score * 3
        matched_genres = [g.name for g in anime.genres if g.name in top_genres]
        scored.append((total, anime, matched_genres))

    scored.sort(key=lambda x: x[0], reverse=True)

    results = []
    for total, anime, matched in scored[:limit]:
        if matched:
            reason = (
                f"You've responded well to {', '.join(matched[:3])} anime, "
                f"and {anime.title} shares those themes."
            )
        else:
            reason = f"{anime.title} is a broadly well-regarded pick that's new to your library."
        results.append({
            "anime": anime,
            "score": round(float(total), 3),
            "source": "content_based" if HAS_SKLEARN else "rule_based",
            "reason": reason,
        })
    return results


def explain_progress(user_anime: models.UserAnime) -> str:
    if not user_anime.anime.episodes:
        return f"You're on episode {user_anime.progress} of {user_anime.anime.title}."
    return f"You're on episode {user_anime.progress} of {user_anime.anime.episodes} in {user_anime.anime.title}."
