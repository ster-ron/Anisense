from typing import List
from fastapi import APIRouter, Depends, Query

from .. import models, schemas
from ..database import FirestoreStore, get_db

router = APIRouter(prefix="/search", tags=["search"])


@router.get("", response_model=List[schemas.AnimeOut])
def search(q: str = Query(..., min_length=1), db: FirestoreStore = Depends(get_db)):
    matches = [
        anime for anime in db.list(models.Anime)
        if q.casefold() in anime.title.casefold()
    ]
    return matches[:25]
