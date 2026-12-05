from datetime import datetime, timedelta, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.core import User, UserSession
from app.schemas.auth import LoginRequest, LoginResponse
from app.utils.security import verify_password, generate_session_token, hash_session_token


SESSION_DURATION_DAYS = 7


def login_user(data: LoginRequest, db: Session) -> LoginResponse:
    username = data.username.strip().lower()
    user = db.scalar(select(User).where(User.username == username))

    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    if not user.is_active:
        raise HTTPException(status_code=403, detail="This account is inactive")

    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(days=SESSION_DURATION_DAYS)
    session_token = generate_session_token()

    db.add(UserSession(user_id=user.id, token_hash=hash_session_token(session_token), expires_at=expires_at, device_name="Web Browser"))
    user.last_login_at = now
    db.commit()

    return LoginResponse(message="Login successful", user_id=user.id, username=user.username, full_name=user.full_name, session_token=session_token, expires_at=expires_at.isoformat())

