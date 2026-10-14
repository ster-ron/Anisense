from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/search", tags=["search"])


@router.get("", response_model=List[schemas.AnimeOut])
def search(q: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    return db.query(models.Anime).filter(models.Anime.title.ilike(f"%{q}%")).limit(25).all()
