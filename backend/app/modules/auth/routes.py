import re
import time

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.models import Profile, User
from app.core.security import create_token, current_user, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["Authentication"])
_failures: dict[str, list[float]] = {}
MAX_FAILS, WINDOW = 6, 300
_DUMMY = hash_password("not-a-real-password")


class Credentials(BaseModel):
    email: str = Field(max_length=160)
    password: str = Field(max_length=128)

    @field_validator("email")
    @classmethod
    def valid_email(cls, v):
        v = v.strip().lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", v):
            raise ValueError("Enter a valid email address")
        return v


class Registration(Credentials):
    name: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("name")
    @classmethod
    def clean_name(cls, v):
        if not v.strip():
            raise ValueError("Enter your name")
        return v.strip()


def _session(u):
    return dict(token=create_token(u), user=dict(id=u.id, name=u.name, email=u.email))


@router.post("/register", status_code=201)
def register(body: Registration, db: Session = Depends(get_db)):
    if db.scalar(select(User).where(User.email == body.email)):
        raise HTTPException(409, "An account with this email already exists")
    u = User(name=body.name, email=body.email, password_hash=hash_password(body.password), token_version=0, profile=Profile(activity="moderate", goal="balanced", diet="none", avoid_tags=[], disliked_foods=[]))
    db.add(u); db.commit()
    return _session(u)


@router.post("/login")
def login(body: Credentials, db: Session = Depends(get_db)):
    now = time.time()
    recent = [t for t in _failures.get(body.email, []) if now - t < WINDOW]
    if len(recent) >= MAX_FAILS:
        raise HTTPException(429, "Too many attempts. Please wait five minutes.")
    u = db.scalar(select(User).where(User.email == body.email))
    ok = verify_password(body.password, u.password_hash if u else _DUMMY)  # same work for unknown emails
    if not u or not ok:
        _failures[body.email] = recent + [now]
        raise HTTPException(401, "Email or password is incorrect")
    _failures.pop(body.email, None)
    return _session(u)


@router.post("/logout", status_code=204)
def logout(user: User = Depends(current_user), db: Session = Depends(get_db)):
    user.token_version += 1
    db.commit()
