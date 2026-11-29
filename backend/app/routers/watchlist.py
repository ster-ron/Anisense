from typing import List
from fastapi import APIRouter, Depends, HTTPException

from .. import models, schemas, auth
from ..database import FirestoreStore, get_db

router = APIRouter(prefix="/watchlist", tags=["watchlist"])


@router.get("", response_model=List[schemas.WatchlistOut])
def list_watchlist(db: FirestoreStore = Depends(get_db), user: models.User = Depends(auth.get_current_user)):
    return db.list(models.Watchlist, filters={"user_id": user.id})


@router.post("", response_model=schemas.WatchlistOut)
def add_to_watchlist(
    payload: schemas.WatchlistIn,
    db: FirestoreStore = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    existing = db.first(
        models.Watchlist,
        {"user_id": user.id, "anime_id": payload.anime_id},
    )
    if existing:
        return existing
    entry = models.Watchlist(user_id=user.id, anime_id=payload.anime_id)
    return db.save(entry)


@router.delete("/{anime_id}")
def remove_from_watchlist(
    anime_id: int,
    db: FirestoreStore = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    entry = db.first(
        models.Watchlist,
        {"user_id": user.id, "anime_id": anime_id},
    )
    if not entry:
        raise HTTPException(404, "Not in watchlist")
    db.delete(entry)
    return {"ok": True}
