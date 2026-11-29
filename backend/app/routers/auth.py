from fastapi import APIRouter, Depends, HTTPException

from .. import models, schemas, auth
from ..database import FirestoreStore, get_db

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=schemas.UserOut)
def register(payload: schemas.UserCreate, db: FirestoreStore = Depends(get_db)):
    if db.first(models.User, {"username": payload.username}):
        raise HTTPException(400, "Username already taken")
    if db.first(models.User, {"email": payload.email}):
        raise HTTPException(400, "Email already registered")

    user = models.User(
        username=payload.username,
        email=payload.email,
        password_hash=auth.hash_password(payload.password),
    )
    return db.save(user)


@router.post("/login", response_model=schemas.Token)
def login(payload: schemas.UserLogin, db: FirestoreStore = Depends(get_db)):
    user = db.first(models.User, {"username": payload.username})
    if not user or not auth.verify_password(payload.password, user.password_hash):
        raise HTTPException(401, "Invalid username or password")
    token = auth.create_access_token({"sub": str(user.id)})
    return {"access_token": token, "token_type": "bearer"}


@router.get("/me", response_model=schemas.UserOut)
def me(current_user: models.User = Depends(auth.get_current_user)):
    return current_user
