from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas, auth
from ..database import get_db

router = APIRouter(prefix="/watchlist", tags=["watchlist"])


@router.get("", response_model=List[schemas.WatchlistOut])
def list_watchlist(db: Session = Depends(get_db), user: models.User = Depends(auth.get_current_user)):
    return db.query(models.Watchlist).filter(models.Watchlist.user_id == user.id).all()


@router.post("", response_model=schemas.WatchlistOut)
def add_to_watchlist(
    payload: schemas.WatchlistIn,
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    existing = (
        db.query(models.Watchlist)
        .filter(models.Watchlist.user_id == user.id, models.Watchlist.anime_id == payload.anime_id)
        .first()
    )
    if existing:
        return existing
    entry = models.Watchlist(user_id=user.id, anime_id=payload.anime_id)
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.delete("/{anime_id}")
def remove_from_watchlist(
    anime_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    entry = (
        db.query(models.Watchlist)
        .filter(models.Watchlist.user_id == user.id, models.Watchlist.anime_id == anime_id)
        .first()
    )
    if not entry:
        raise HTTPException(404, "Not in watchlist")
    db.delete(entry)
    db.commit()
    return {"ok": True}
