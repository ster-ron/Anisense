from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from .. import models, schemas, auth
from ..database import get_db

router = APIRouter(prefix="/library", tags=["library"])


@router.get("", response_model=List[schemas.LibraryOut])
def get_library(
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    q = db.query(models.UserAnime).filter(models.UserAnime.user_id == user.id)
    if status:
        q = q.filter(models.UserAnime.status == status)
    return q.all()


@router.post("", response_model=schemas.LibraryOut)
def upsert_library(
    payload: schemas.LibraryUpsert,
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    if not db.query(models.Anime).filter(models.Anime.id == payload.anime_id).first():
        raise HTTPException(404, "I couldn't find an anime matching that title.")

    entry = (
        db.query(models.UserAnime)
        .filter(models.UserAnime.user_id == user.id, models.UserAnime.anime_id == payload.anime_id)
        .first()
    )
    if not entry:
        entry = models.UserAnime(user_id=user.id, anime_id=payload.anime_id)
        db.add(entry)

    entry.status = payload.status
    entry.progress = payload.progress or entry.progress or 0
    if payload.status == "watching" and not entry.started_at:
        entry.started_at = datetime.utcnow()
    if payload.status == "completed":
        entry.completed_at = datetime.utcnow()

    db.commit()
    db.refresh(entry)
    return entry


@router.patch("/{entry_id}", response_model=schemas.LibraryOut)
def update_library_entry(
    entry_id: int,
    payload: schemas.LibraryUpsert,
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    entry = (
        db.query(models.UserAnime)
        .filter(models.UserAnime.id == entry_id, models.UserAnime.user_id == user.id)
        .first()
    )
    if not entry:
        raise HTTPException(404, "Library entry not found")
    entry.status = payload.status
    if payload.progress is not None:
        entry.progress = payload.progress
    entry.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(entry)
    return entry
