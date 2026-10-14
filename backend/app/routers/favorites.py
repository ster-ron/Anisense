from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas, auth
from ..database import get_db

router = APIRouter(prefix="/favorites", tags=["favorites"])


@router.get("", response_model=List[schemas.FavoriteOut])
def list_favorites(db: Session = Depends(get_db), user: models.User = Depends(auth.get_current_user)):
    return db.query(models.Favorite).filter(models.Favorite.user_id == user.id).all()


@router.post("", response_model=schemas.FavoriteOut)
def add_favorite(
    payload: schemas.FavoriteIn,
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    existing = (
        db.query(models.Favorite)
        .filter(models.Favorite.user_id == user.id, models.Favorite.anime_id == payload.anime_id)
        .first()
    )
    if existing:
        return existing
    entry = models.Favorite(user_id=user.id, anime_id=payload.anime_id)
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.delete("/{anime_id}")
def remove_favorite(
    anime_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    entry = (
        db.query(models.Favorite)
        .filter(models.Favorite.user_id == user.id, models.Favorite.anime_id == anime_id)
        .first()
    )
    if not entry:
        raise HTTPException(404, "Not in favorites")
    db.delete(entry)
    db.commit()
    return {"ok": True}
