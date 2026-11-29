from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query

from .. import models, schemas, auth
from ..database import FirestoreStore, get_db

router = APIRouter(prefix="/library", tags=["library"])


@router.get("", response_model=List[schemas.LibraryOut])
def get_library(
    status: Optional[str] = None,
    db: FirestoreStore = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    filters = {"user_id": user.id}
    if status:
        filters["status"] = status
    return db.list(models.UserAnime, filters=filters)


@router.post("", response_model=schemas.LibraryOut)
def upsert_library(
    payload: schemas.LibraryUpsert,
    db: FirestoreStore = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    if not db.get_by_id(models.Anime, payload.anime_id):
        raise HTTPException(404, "I couldn't find an anime matching that title.")

    entry = db.first(
        models.UserAnime,
        {"user_id": user.id, "anime_id": payload.anime_id},
    )
    if not entry:
        entry = models.UserAnime(user_id=user.id, anime_id=payload.anime_id)

    entry.status = payload.status
    entry.progress = payload.progress or entry.progress or 0
    if payload.status == "watching" and not entry.started_at:
        entry.started_at = datetime.utcnow()
    if payload.status == "completed":
        entry.completed_at = datetime.utcnow()

    db.save(entry)
    entry.anime = db.get_by_id(models.Anime, entry.anime_id)
    return entry


@router.patch("/{entry_id}", response_model=schemas.LibraryOut)
def update_library_entry(
    entry_id: int,
    payload: schemas.LibraryUpsert,
    db: FirestoreStore = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    entry = db.get_by_id(models.UserAnime, entry_id)
    if not entry or entry.user_id != user.id:
        raise HTTPException(404, "Library entry not found")
    entry.status = payload.status
    if payload.progress is not None:
        entry.progress = payload.progress
    entry.updated_at = datetime.utcnow()
    db.save(entry)
    return entry
