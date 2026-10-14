from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas, auth
from ..database import get_db

router = APIRouter(prefix="/ratings", tags=["ratings"])


@router.get("", response_model=List[schemas.RatingOut])
def list_ratings(db: Session = Depends(get_db), user: models.User = Depends(auth.get_current_user)):
    return db.query(models.Rating).filter(models.Rating.user_id == user.id).all()


@router.post("", response_model=schemas.RatingOut)
def rate_anime(
    payload: schemas.RatingIn,
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    if not (1 <= payload.rating <= 5):
        raise HTTPException(400, "Rating must be between 1 and 5")
    entry = (
        db.query(models.Rating)
        .filter(models.Rating.user_id == user.id, models.Rating.anime_id == payload.anime_id)
        .first()
    )
    if not entry:
        entry = models.Rating(user_id=user.id, anime_id=payload.anime_id, rating=payload.rating)
        db.add(entry)
    else:
        entry.rating = payload.rating
    db.commit()
    db.refresh(entry)
    return entry
