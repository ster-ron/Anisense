from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import models, schemas, auth
from ..database import get_db
from ..recommendation_engine import recommend_for_user

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.get("", response_model=List[schemas.RecommendationOut])
def get_recommendations(
    limit: int = 10,
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    results = recommend_for_user(db, user, limit=limit)
    out = []
    for r in results:
        rec = models.Recommendation(
            user_id=user.id,
            anime_id=r["anime"].id,
            reason=r["reason"],
            source=r["source"],
            score=r["score"],
        )
        db.add(rec)
        out.append(rec)
    db.commit()
    for rec in out:
        db.refresh(rec)
    return out


@router.post("/refresh", response_model=List[schemas.RecommendationOut])
def refresh_recommendations(
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    return get_recommendations(limit=10, db=db, user=user)
