from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.core import User
from app.schemas.auth import CheckUsernameRequest, CheckUsernameResponse, RegisterRequest, RegisterResponse
from app.utils.security import hash_password


def check_username(data: CheckUsernameRequest, db: Session) -> CheckUsernameResponse:
    username = data.username.strip().lower()
    existing_user = db.scalar(select(User).where(User.username == username))
    return CheckUsernameResponse(username=username, available=existing_user is None)


def register_user(data: RegisterRequest, db: Session) -> RegisterResponse:
    username, email, full_name = data.username.strip().lower(), str(data.email).strip().lower(), data.full_name.strip()

    if db.scalar(select(User).where(User.username == username)):
        raise HTTPException(status_code=409, detail="Username already exists")

    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status_code=409, detail="Email already exists")

    user = User(username=username, email=email, password_hash=hash_password(data.password), full_name=full_name)

    try:
        db.add(user)
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Username or email already exists")

    return RegisterResponse(message="Registration successful", user_id=user.id, username=user.username)

