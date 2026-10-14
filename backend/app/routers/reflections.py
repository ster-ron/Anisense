from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas, auth
from ..database import get_db

router = APIRouter(prefix="/reflections", tags=["reflections"])


@router.get("", response_model=List[schemas.ReflectionOut])
def list_reflections(db: Session = Depends(get_db), user: models.User = Depends(auth.get_current_user)):
    return db.query(models.AnimeReflection).filter(models.AnimeReflection.user_id == user.id).all()


@router.post("", response_model=schemas.ReflectionOut)
def create_or_update_reflection(
    payload: schemas.ReflectionIn,
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    entry = (
        db.query(models.AnimeReflection)
        .filter(models.AnimeReflection.user_id == user.id, models.AnimeReflection.anime_id == payload.anime_id)
        .first()
    )
    if not entry:
        entry = models.AnimeReflection(user_id=user.id, anime_id=payload.anime_id)
        db.add(entry)

    entry.synopsis = payload.synopsis
    entry.lessons_learned = payload.lessons_learned
    entry.personal_thoughts = payload.personal_thoughts
    entry.favorite_character = payload.favorite_character
    entry.favorite_moment = payload.favorite_moment
    entry.visibility = payload.visibility

    db.commit()
    db.refresh(entry)
    return entry
