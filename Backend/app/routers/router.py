
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.databases.connection import get_db
from app.schemas.auth import CheckUsernameRequest, CheckUsernameResponse, RegisterRequest, RegisterResponse, LoginRequest, LoginResponse
from app.services.registration import check_username, register_user
from app.services.login import login_user

from app.models.core import User
from app.services.dashboard import get_dashboard
from app.schemas.dashboard import DashboardResponse

from app.schemas.account_ex import AccountCreate, AccountUpdate, AccountStatusUpdate, AccountResponse, AccountListResponse
from app.services.account_ex import get_accounts, get_account, create_account, update_account, update_account_status

from app.schemas.budget_limit_ex import BudgetCreate, BudgetUpdate, BudgetStatusUpdate, BudgetResponse, BudgetListResponse
from app.services.budget_limit_ex import get_budgets, get_budget, create_budget, update_budget, update_budget_status
from app.models.expense import Budget

from app.utils.dependencies import get_current_user



router = APIRouter()

auth_router = APIRouter(prefix="/api/auth", tags=["Authentication"])
dashboard_router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])
account_router = APIRouter(prefix="/api/expenses/accounts", tags=["Expense Accounts"])
budget_router = APIRouter(prefix="/api/expenses/budgets", tags=["Expense Budgets"])


# AUTHENTICATION

@auth_router.post("/check-username", response_model=CheckUsernameResponse)
def check_username_endpoint(data: CheckUsernameRequest, db: Session = Depends(get_db)):
    return check_username(data, db)


@auth_router.post("/register", response_model=RegisterResponse)
def register_endpoint(data: RegisterRequest, db: Session = Depends(get_db)):
    return register_user(data, db)


@auth_router.post("/login", response_model=LoginResponse)
def login_endpoint(data: LoginRequest, db: Session = Depends(get_db)):
    return login_user(data, db)


# DASHBOARD

@dashboard_router.get("/", response_model=DashboardResponse)
def dashboard_endpoint(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return get_dashboard(current_user.id, db)

# ACCOUNTS

@account_router.get("/", response_model=AccountListResponse)
def read_accounts(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_accounts(db, current_user.id)


@account_router.get("/{account_id}", response_model=AccountResponse)
def read_account(account_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    account = get_account(db, current_user.id, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    return account


@account_router.post("/", response_model=AccountResponse, status_code=201)
def add_account(data: AccountCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return create_account(db, current_user.id, data)


@account_router.put("/{account_id}", response_model=AccountResponse)
def edit_account(account_id: int, data: AccountUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    account = get_account(db, current_user.id, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    result = update_account(db, account, data)
    if result is None:
        raise HTTPException(status_code=400, detail="No account details provided")

    return result


@account_router.patch("/{account_id}/status", response_model=AccountResponse)
def change_account_status(account_id: int, data: AccountStatusUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    account = get_account(db, current_user.id, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    return update_account_status(db, account, data.is_active)


#BUDGET LIMIT

@budget_router.get("/", response_model=BudgetListResponse)
def read_budgets(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_budgets(db, current_user.id)


@budget_router.get("/{budget_id}", response_model=BudgetResponse)
def read_budget(budget_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    budget = get_budget(db, current_user.id, budget_id)
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    return budget


@budget_router.post("/", response_model=BudgetResponse, status_code=201)
def add_budget(data: BudgetCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        return create_budget(db, current_user.id, data)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@budget_router.put("/{budget_id}", response_model=BudgetResponse)
def edit_budget(budget_id: int, data: BudgetUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    budget = db.query(Budget).filter(Budget.id == budget_id, Budget.user_id == current_user.id).first()
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")

    try:
        result = update_budget(db, budget, data)
        if result is None:
            raise HTTPException(status_code=400, detail="No budget details provided")
        return result
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@budget_router.patch("/{budget_id}/status", response_model=BudgetResponse)
def change_budget_status(budget_id: int, data: BudgetStatusUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    budget = db.query(Budget).filter(Budget.id == budget_id, Budget.user_id == current_user.id).first()
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")

    return update_budget_status(db, budget, data.is_active)


# REGISTER ALL ROUTERS

router.include_router(auth_router)
router.include_router(dashboard_router)
router.include_router(account_router)
router.include_router(budget_router)
