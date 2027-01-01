from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException

from .. import models, schemas, auth
from ..database import FirestoreStore, get_db
from ..services import require_anime, update_entry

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
    anime = require_anime(db, payload.anime_id)
    entry = db.first(
        models.UserAnime,
        {"user_id": user.id, "anime_id": payload.anime_id},
    )
    if not entry:
        entry = models.UserAnime(user_id=user.id, anime_id=payload.anime_id)

    return update_entry(db, entry, anime, payload.status, payload.progress)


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
    anime = require_anime(db, entry.anime_id)
    return update_entry(db, entry, anime, payload.status, payload.progress)
