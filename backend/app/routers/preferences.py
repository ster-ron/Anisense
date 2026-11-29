from typing import List
from fastapi import APIRouter, Depends

from .. import models, schemas, auth
from ..database import FirestoreStore, get_db

router = APIRouter(prefix="/preferences", tags=["preferences"])


@router.post("")
def set_preferences(
    payload: List[schemas.PreferenceIn],
    db: FirestoreStore = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    """Bulk-set onboarding preferences (genres, mood, length, story style) — solves the cold-start problem."""
    for p in payload:
        entry = models.UserPreference(
            user_id=user.id,
            preference_type=p.preference_type,
            preference_value=p.preference_value,
            weight=p.weight or 1.0,
        )
        db.save(entry)
    return {"ok": True, "count": len(payload)}


@router.get("")
def get_preferences(db: FirestoreStore = Depends(get_db), user: models.User = Depends(auth.get_current_user)):
    return db.list(models.UserPreference, filters={"user_id": user.id})
