import os
from datetime import datetime, timedelta
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from firebase_admin import auth as firebase_auth

from . import models
from .database import FirestoreStore, get_db

SECRET_KEY = os.getenv("SECRET_KEY", "insecure-dev-secret-change-me")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def find_user_by_email(db: FirestoreStore, email: str) -> Optional[models.User]:
    return next(
        (user for user in db.list(models.User) if user.email.lower() == email.lower()),
        None,
    )


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: FirestoreStore = Depends(get_db),
) -> models.User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        decoded = firebase_auth.verify_id_token(token)
        firebase_uid = decoded.get("uid")
        email = decoded.get("email")
        if not firebase_uid:
            raise credentials_exception
    except Exception:
        raise credentials_exception

    user = db.first(models.User, {"firebase_uid": firebase_uid})
    # Only a verified address proves this person owns the older account.
    if user is None and email and decoded.get("email_verified"):
        user = find_user_by_email(db, email)
        if user is not None:
            user.firebase_uid = firebase_uid
            db.save(user)
    if user is None:
        raise credentials_exception
    return user


def require_admin(user: models.User = Depends(get_current_user)) -> models.User:
    if user.role != models.Role.admin:
        raise HTTPException(status_code=403, detail="Admin access required")
    return user
