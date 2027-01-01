from datetime import datetime
from typing import List
from fastapi import APIRouter, Depends, HTTPException

from .. import models, schemas, auth
from ..database import FirestoreStore, get_db
from ..services import require_anime

router = APIRouter(prefix="/ratings", tags=["ratings"])


@router.get("", response_model=List[schemas.RatingOut])
def list_ratings(db: FirestoreStore = Depends(get_db), user: models.User = Depends(auth.get_current_user)):
    return db.list(models.Rating, filters={"user_id": user.id})


@router.post("", response_model=schemas.RatingOut)
def rate_anime(
    payload: schemas.RatingIn,
    db: FirestoreStore = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    if not (1 <= payload.rating <= 5):
        raise HTTPException(400, "Rating must be between 1 and 5")
    require_anime(db, payload.anime_id)
    entry = db.first(
        models.Rating,
        {"user_id": user.id, "anime_id": payload.anime_id},
    )
    if not entry:
        entry = models.Rating(user_id=user.id, anime_id=payload.anime_id, rating=payload.rating)
    else:
        entry.rating = payload.rating
        entry.updated_at = datetime.utcnow()
    return db.save(entry)
