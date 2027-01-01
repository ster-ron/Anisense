"""Rules shared by several routers."""
from datetime import datetime
from typing import Optional

from fastapi import HTTPException

from . import models
from .database import FirestoreStore


def require_anime(db: FirestoreStore, anime_id: int) -> models.Anime:
    anime = db.get_by_id(models.Anime, anime_id)
    if not anime:
        raise HTTPException(404, "I couldn't find an anime matching that title.")
    return anime


def update_entry(
    db: FirestoreStore,
    entry: models.UserAnime,
    anime: models.Anime,
    status: models.LibraryStatus,
    progress: Optional[int] = None,
) -> models.UserAnime:
    """Save a library entry, keeping its dates in step with its status."""
    now = datetime.utcnow()
    if progress is not None:
        entry.progress = min(progress, anime.episodes) if anime.episodes else progress
    if status == models.LibraryStatus.watching and not entry.started_at:
        entry.started_at = now
    newly_completed = entry.status != models.LibraryStatus.completed or not entry.completed_at
    if status == models.LibraryStatus.completed and newly_completed:
        entry.completed_at = now
    entry.status = status
    entry.updated_at = now
    db.save(entry)
    entry.anime = anime
    return entry
