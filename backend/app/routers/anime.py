from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from .. import models, schemas, auth
from ..database import get_db

router = APIRouter(prefix="/anime", tags=["anime"])


@router.get("", response_model=List[schemas.AnimeOut])
def list_anime(
    q: Optional[str] = None,
    genre: Optional[str] = None,
    year: Optional[int] = None,
    status: Optional[str] = None,
    limit: int = Query(50, le=200),
    offset: int = 0,
    db: Session = Depends(get_db),
):
    query = db.query(models.Anime)
    if q:
        query = query.filter(models.Anime.title.ilike(f"%{q}%"))
    if year:
        query = query.filter(models.Anime.release_year == year)
    if status:
        query = query.filter(models.Anime.status == status)
    if genre:
        query = query.join(models.Anime.genres).filter(models.Genre.name.ilike(genre))
    return query.order_by(models.Anime.title).offset(offset).limit(limit).all()


@router.get("/{anime_id}", response_model=schemas.AnimeOut)
def get_anime(anime_id: int, db: Session = Depends(get_db)):
    anime = db.query(models.Anime).filter(models.Anime.id == anime_id).first()
    if not anime:
        raise HTTPException(404, "I couldn't find an anime matching that title.")
    return anime


@router.post("", response_model=schemas.AnimeOut)
def create_anime(
    payload: schemas.AnimeCreate,
    db: Session = Depends(get_db),
    admin: models.User = Depends(auth.require_admin),
):
    anime = models.Anime(
        title=payload.title,
        description=payload.description,
        episodes=payload.episodes,
        status=payload.status,
        release_year=payload.release_year,
        studio=payload.studio,
        cover_image=payload.cover_image,
    )
    for name in payload.genre_names:
        genre = db.query(models.Genre).filter(models.Genre.name.ilike(name)).first()
        if not genre:
            genre = models.Genre(name=name)
            db.add(genre)
            db.flush()
        anime.genres.append(genre)
    db.add(anime)
    db.commit()
    db.refresh(anime)
    return anime
