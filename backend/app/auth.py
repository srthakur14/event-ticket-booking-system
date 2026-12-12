"""Registration and login endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import security
from app.deps import get_current_user, get_db
from app.models import User
from app.schemas import Credentials, Token, UserOut

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=201)
def register(data: Credentials, request: Request, db: Session = Depends(get_db)):
    email = data.email.lower()
    user = User(
        email=email,
        password_hash=security.hash_password(data.password),
        is_admin=email == request.app.state.admin_email,
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        raise HTTPException(409, "Email is already registered")
    return user


@router.post("/login", response_model=Token)
def login(data: Credentials, request: Request, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email.lower()))
    if user is None or not security.verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Invalid email or password")
    return Token(access_token=security.create_token(user.id, request.app.state.jwt_secret))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    """Lets the frontend find out who is logged in and whether they are an admin."""
    return user
