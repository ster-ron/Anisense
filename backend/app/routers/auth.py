from fastapi import APIRouter, Depends, HTTPException, Header
from firebase_admin import auth as firebase_auth

from .. import models, schemas, auth
from ..database import FirestoreStore, get_db

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/firebase-profile", response_model=schemas.UserOut)
def create_firebase_profile(
    payload: schemas.FirebaseProfileCreate,
    authorization: str = Header(...),
    db: FirestoreStore = Depends(get_db),
):
    if not authorization.startswith("Bearer "):
        raise HTTPException(401, "Invalid Firebase credentials")

    try:
        decoded = firebase_auth.verify_id_token(authorization.split(" ", 1)[1])
    except Exception:
        raise HTTPException(401, "Invalid Firebase credentials")

    firebase_uid = decoded.get("uid")
    email = decoded.get("email")
    if not firebase_uid or not email:
        raise HTTPException(401, "Firebase account is missing required information")

    existing = db.first(models.User, {"firebase_uid": firebase_uid})
    if existing:
        return existing

    existing_email = auth.find_user_by_email(db, email)
    if existing_email:
        if not decoded.get("email_verified"):
            raise HTTPException(403, "An AniSense account already uses this email. Verify the email to link it.")
        existing_email.firebase_uid = firebase_uid
        return db.save(existing_email)

    if db.first(models.User, {"username": payload.username}):
        raise HTTPException(400, "Username already taken")

    user = models.User(
        username=payload.username,
        email=email,
        firebase_uid=firebase_uid,
    )
    return db.save(user)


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
    # Accounts created through Firebase have no password hash.
    if not user or not user.password_hash or not auth.verify_password(payload.password, user.password_hash):
        raise HTTPException(401, "Invalid username or password")
    token = auth.create_access_token({"sub": str(user.id)})
    return {"access_token": token, "token_type": "bearer"}


@router.get("/me", response_model=schemas.UserOut)
def me(current_user: models.User = Depends(auth.get_current_user)):
    return current_user
