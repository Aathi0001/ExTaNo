from datetime import datetime, timezone

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.databases.connection import get_db
from app.models.core import User, UserSession
from app.utils.security import hash_session_token


security = HTTPBearer()


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)) -> User:
    token_hash = hash_session_token(credentials.credentials)
    now = datetime.now(timezone.utc)

    result = db.execute(select(User, UserSession).join(UserSession, UserSession.user_id == User.id).where(UserSession.token_hash == token_hash, UserSession.revoked_at.is_(None), UserSession.expires_at > now)).first()

    if not result:
        raise HTTPException(status_code=401, detail="Invalid or expired session")

    user, session = result

    if not user.is_active:
        raise HTTPException(status_code=403, detail="This account is inactive")

    return user

