
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.databases.connection import get_db
from app.schemas.auth import CheckUsernameRequest, CheckUsernameResponse, RegisterRequest, RegisterResponse, LoginRequest, LoginResponse
from app.services.registration import check_username, register_user
from app.services.login import login_user

from app.models.core import User
from app.services.dashboard import get_dashboard
from app.schemas.dashboard import DashboardResponse
from app.utils.dependencies import get_current_user


router = APIRouter()

auth_router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@auth_router.post("/check-username", response_model=CheckUsernameResponse)
def check_username_endpoint(data: CheckUsernameRequest, db: Session = Depends(get_db)):
    return check_username(data, db)


@auth_router.post("/register", response_model=RegisterResponse)
def register_endpoint(data: RegisterRequest, db: Session = Depends(get_db)):
    return register_user(data, db)


@auth_router.post("/login", response_model=LoginResponse)
def login_endpoint(data: LoginRequest, db: Session = Depends(get_db)):
    return login_user(data, db)


router.include_router(auth_router)


@router.get("/api/dashboard", response_model=DashboardResponse, tags=["Dashboard"])
def dashboard_endpoint(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return get_dashboard(current_user.id, db)

