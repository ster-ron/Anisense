from datetime import datetime
from typing import List
from fastapi import APIRouter, Depends

from .. import models, schemas, auth
from ..database import FirestoreStore, get_db
from ..services import require_anime

router = APIRouter(prefix="/reflections", tags=["reflections"])


@router.get("", response_model=List[schemas.ReflectionOut])
def list_reflections(db: FirestoreStore = Depends(get_db), user: models.User = Depends(auth.get_current_user)):
    return db.list(models.AnimeReflection, filters={"user_id": user.id})


@router.post("", response_model=schemas.ReflectionOut)
def create_or_update_reflection(
    payload: schemas.ReflectionIn,
    db: FirestoreStore = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    require_anime(db, payload.anime_id)
    entry = db.first(
        models.AnimeReflection,
        {"user_id": user.id, "anime_id": payload.anime_id},
    )
    if not entry:
        entry = models.AnimeReflection(user_id=user.id, anime_id=payload.anime_id)

    entry.synopsis = payload.synopsis
    entry.lessons_learned = payload.lessons_learned
    entry.personal_thoughts = payload.personal_thoughts
    entry.favorite_character = payload.favorite_character
    entry.favorite_moment = payload.favorite_moment
    entry.visibility = payload.visibility
    entry.updated_at = datetime.utcnow()

    return db.save(entry)
