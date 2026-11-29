from typing import List
from fastapi import APIRouter, Depends, HTTPException

from .. import models, schemas, auth
from ..database import FirestoreStore, get_db

router = APIRouter(prefix="/favorites", tags=["favorites"])


@router.get("", response_model=List[schemas.FavoriteOut])
def list_favorites(db: FirestoreStore = Depends(get_db), user: models.User = Depends(auth.get_current_user)):
    return db.list(models.Favorite, filters={"user_id": user.id})


@router.post("", response_model=schemas.FavoriteOut)
def add_favorite(
    payload: schemas.FavoriteIn,
    db: FirestoreStore = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    existing = db.first(
        models.Favorite,
        {"user_id": user.id, "anime_id": payload.anime_id},
    )
    if existing:
        return existing
    entry = models.Favorite(user_id=user.id, anime_id=payload.anime_id)
    return db.save(entry)


@router.delete("/{anime_id}")
def remove_favorite(
    anime_id: int,
    db: FirestoreStore = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    entry = db.first(
        models.Favorite,
        {"user_id": user.id, "anime_id": anime_id},
    )
    if not entry:
        raise HTTPException(404, "Not in favorites")
    db.delete(entry)
    return {"ok": True}
