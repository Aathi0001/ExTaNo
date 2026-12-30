
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import date

from app.databases.connection import get_db
from app.schemas.auth import CheckUsernameRequest, CheckUsernameResponse, RegisterRequest, RegisterResponse, LoginRequest, LoginResponse
from app.services.registration import check_username, register_user
from app.services.login import login_user


from app.schemas.expense import AccountCreate, AccountUpdate, AccountStatusUpdate, AccountResponse, AccountListResponse
from app.services.expense.account_ex import get_accounts, get_account, create_account, update_account, update_account_status


from app.schemas.expense import CategoryCreate, CategoryUpdate, CategoryStatusUpdate, CategoryResponse, CategoryListResponse
from app.services.expense.category_ex import get_categories, get_category, create_category, update_category, update_category_status

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.models.core import User
from app.models.expense import Budget
from app.schemas.expense import BudgetCreate, BudgetUpdate, BudgetStatusUpdate, BudgetResponse, BudgetListResponse
from app.services.expense.budget_ex import get_budgets, get_budget, create_budget, update_budget, update_budget_status, delete_budget



from fastapi import Response
from app.models.expense import RecurringTransaction
from app.schemas.expense import RecurringTransactionCreate, RecurringTransactionUpdate, RecurringTransactionStatusUpdate, RecurringTransactionResponse
from app.services.expense.recurring_transaction_ex import get_recurring_transactions, get_recurring_transaction, create_recurring_transaction, update_recurring_transaction, update_recurring_transaction_status, delete_recurring_transaction, sync_due_recurring_transactions



from app.models.expense import PaymentMethod
from app.schemas.expense import PaymentMethodCreate, PaymentMethodUpdate, PaymentMethodStatusUpdate, PaymentMethodResponse, PaymentMethodListResponse
from app.services.expense.payment_method_ex import get_payment_methods, get_payment_method, create_payment_method, update_payment_method, update_payment_method_status, delete_payment_method



from app.models.core import User
from app.services.dashboard import get_dashboard
from app.schemas.dashboard import DashboardResponse



from app.schemas.budget_limit_ex import BudgetCreate, BudgetUpdate, BudgetStatusUpdate, BudgetResponse, BudgetListResponse
from app.services.budget_limit_ex import get_budgets, get_budget, create_budget, update_budget, update_budget_status
from app.models.expense import Budget


from app.schemas.category import CategoryCreate, CategoryUpdate, CategoryStatusUpdate, CategoryResponse, ColorPaletteResponse
from app.services.category import get_categories, get_category, get_category_colors, create_category, update_category, update_category_status
from app.models.expense import Budget, Category
from app.models.core import ColorPalette

from app.schemas.payment_method_ex import PaymentMethodCreate, PaymentMethodUpdate, PaymentMethodStatusUpdate, PaymentMethodResponse
from app.schemas.recurring_transaction_ex import RecurringTransactionCreate, RecurringTransactionUpdate, RecurringTransactionStatusUpdate, RecurringTransactionResponse
from app.schemas.tags_ex import ExpenseTagCreate, ExpenseTagUpdate, ExpenseTagResponse
from app.services.payment_method_ex import get_payment_methods, get_payment_method, create_payment_method, update_payment_method, update_payment_method_status
from app.services.recurring_transaction_ex import get_recurring_transactions, get_recurring_transaction, create_recurring_transaction, update_recurring_transaction, update_recurring_transaction_status
from app.services.tags_ex import get_expense_tags, get_expense_tag, create_expense_tag, update_expense_tag, delete_expense_tag
from app.models.expense import PaymentMethod, RecurringTransaction, ExpenseTag

from app.schemas.expense_overview import ExpenseOverviewResponse
from app.services.expense_overview import get_expense_overview

from app.schemas.expense_transaction import TransactionSummaryResponse, TransactionListResponse, TransactionCreateRequest, TransactionUpdateRequest, TransactionItemResponse
from app.services.expense_transaction import get_transaction_summary, get_transactions, create_transaction, update_transaction, delete_transaction

from app.services.recurring_scheduler_ex import sync_due_recurring_transactions

from app.utils.dependencies import get_current_user



from app.schemas.notes_recent import (
    NoteCreate,
    NoteDetailOut,
    NoteListResponse,
    NoteUpdate,
)
from app.services.notes_recent import (
    create_note,
    delete_note,
    get_note_detail,
    list_recent_notes,
    update_note,
)



from app.schemas.notes_collection import (
    CollectionSummaryOut,
    NoteFolderCreate,
    NoteFolderOut,
    NoteFolderUpdate,
)
from app.services.notes_collection import (
    create_folder,
    delete_folder,
    get_collection_summary,
    list_folders,
    update_folder,
)

from app.schemas.tags_no import NoteTagCreate, NoteTagResponse, NoteTagUpdate
from app.services.tags_no import (
    create_note_tag,
    delete_note_tag,
    get_note_tag,
    get_note_tags,
    update_note_tag,
)


router = APIRouter()

auth_router = APIRouter(prefix="/api/auth", tags=["Authentication"])
dashboard_router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])
account_router = APIRouter(prefix="/api/expenses/accounts", tags=["Expense Accounts"])
budget_router = APIRouter(prefix="/api/expenses/budgets", tags=["Expense Budgets"])
category_router = APIRouter(prefix="/api/expenses/categories", tags=["Expense Categories"])
payment_method_router = APIRouter(prefix="/api/expenses/payment-methods", tags=["Expense Payment Methods"])
recurring_transaction_router = APIRouter(prefix="/api/expenses/recurring-transactions", tags=["Recurring Transactions"])
expense_tag_router = APIRouter(prefix="/api/expenses/tags", tags=["Expense Tags"])
expense_overview_router = APIRouter(prefix="/api/expenses/overview", tags=["Expense Overview"])
transaction_router = APIRouter(prefix="/api/expenses/transactions", tags=["Transactions"])

notes_recent_router = APIRouter(prefix="/api/notes", tags=["Notes - Recent"])
notes_collection_router = APIRouter(prefix="/api/notes/collections", tags=["Notes - Collections"])
note_tag_router = APIRouter(prefix="/api/notes/tags", tags=["Notes - Tags"])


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
    sync_due_recurring_transactions(db, current_user.id)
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

#==========================================================================

# CATEGORY

@category_router.get("/", response_model=CategoryListResponse)
def read_categories(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_categories(db, current_user.id)


@category_router.get("/{category_id}", response_model=CategoryResponse)
def read_category(category_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    category = get_category(db, current_user.id, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category


@category_router.post("/", response_model=CategoryResponse, status_code=201)
def add_category(data: CategoryCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        return create_category(db, current_user.id, data)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@category_router.put("/{category_id}", response_model=CategoryResponse)
def edit_category(category_id: int, data: CategoryUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    category = get_category(db, current_user.id, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    try:
        result = update_category(db, category, data)
        if result is None:
            raise HTTPException(status_code=400, detail="No category details provided")
        return result
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@category_router.patch("/{category_id}/status", response_model=CategoryResponse)
def change_category_status(category_id: int, data: CategoryStatusUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    category = get_category(db, current_user.id, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return update_category_status(db, category, data.is_active)


#======================================================================================
# BUDGET LIMIT

@budget_router.get("/", response_model=BudgetListResponse)
def read_budgets(
    year: int | None = Query(default=None),
    month: int | None = Query(default=None, ge=1, le=12),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    selected_year = year or date.today().year
    return get_budgets(db, current_user.id, selected_year, month)


@budget_router.get("/{budget_id}", response_model=BudgetResponse)
def read_budget(
    budget_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    budget = get_budget(db, current_user.id, budget_id)

    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")

    return budget


@budget_router.post("/", response_model=BudgetResponse, status_code=201)
def add_budget(
    data: BudgetCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return create_budget(db, current_user.id, data)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@budget_router.put("/{budget_id}", response_model=BudgetResponse)
def edit_budget(
    budget_id: int,
    data: BudgetUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    budget = db.query(Budget).filter(
        Budget.id == budget_id,
        Budget.user_id == current_user.id
    ).first()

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
def change_budget_status(
    budget_id: int,
    data: BudgetStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    budget = db.query(Budget).filter(
        Budget.id == budget_id,
        Budget.user_id == current_user.id
    ).first()

    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")

    try:
        return update_budget_status(db, budget, data.is_active)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@budget_router.delete("/{budget_id}", status_code=204)
def remove_budget(
    budget_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    budget = db.query(Budget).filter(
        Budget.id == budget_id,
        Budget.user_id == current_user.id
    ).first()

    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")

    delete_budget(db, budget)
    

#=====================================================================================
    

# PAYMENT METHODS

@payment_method_router.get("/", response_model=PaymentMethodListResponse)
def read_payment_methods(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_payment_methods(db, current_user.id)


@payment_method_router.get("/{payment_method_id}", response_model=PaymentMethodResponse)
def read_payment_method(payment_method_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    payment_method = get_payment_method(db, current_user.id, payment_method_id)

    if not payment_method:
        raise HTTPException(status_code=404, detail="Payment method not found")

    return payment_method


@payment_method_router.post("/", response_model=PaymentMethodResponse, status_code=201)
def add_payment_method(data: PaymentMethodCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        return create_payment_method(db, current_user.id, data)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@payment_method_router.put("/{payment_method_id}", response_model=PaymentMethodResponse)
def edit_payment_method(payment_method_id: int, data: PaymentMethodUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    payment_method = db.query(PaymentMethod).filter(
        PaymentMethod.id == payment_method_id,
        PaymentMethod.user_id == current_user.id
    ).first()

    if not payment_method:
        raise HTTPException(status_code=404, detail="Payment method not found")

    try:
        result = update_payment_method(db, payment_method, data)

        if result is None:
            raise HTTPException(status_code=400, detail="No payment method details provided")

        return result

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@payment_method_router.patch("/{payment_method_id}/status", response_model=PaymentMethodResponse)
def change_payment_method_status(payment_method_id: int, data: PaymentMethodStatusUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    payment_method = db.query(PaymentMethod).filter(
        PaymentMethod.id == payment_method_id,
        PaymentMethod.user_id == current_user.id
    ).first()

    if not payment_method:
        raise HTTPException(status_code=404, detail="Payment method not found")

    return update_payment_method_status(db, payment_method, data.is_active)


@payment_method_router.delete("/{payment_method_id}", status_code=204)
def remove_payment_method(payment_method_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    payment_method = db.query(PaymentMethod).filter(
        PaymentMethod.id == payment_method_id,
        PaymentMethod.user_id == current_user.id
    ).first()

    if not payment_method:
        raise HTTPException(status_code=404, detail="Payment method not found")

    delete_payment_method(db, payment_method)
    
# RECURRING TRANSACTIONS

@recurring_transaction_router.get("/", response_model=list[RecurringTransactionResponse])
def read_recurring_transactions(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    sync_due_recurring_transactions(db, current_user.id)
    return get_recurring_transactions(db, current_user.id)


@recurring_transaction_router.get("/{recurring_transaction_id}", response_model=RecurringTransactionResponse)
def read_recurring_transaction(recurring_transaction_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    recurring_transaction = get_recurring_transaction(db, current_user.id, recurring_transaction_id)

    if not recurring_transaction:
        raise HTTPException(status_code=404, detail="Recurring transaction not found")

    return recurring_transaction


@recurring_transaction_router.post("/", response_model=RecurringTransactionResponse, status_code=201)
def add_recurring_transaction(data: RecurringTransactionCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        return create_recurring_transaction(db, current_user.id, data)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@recurring_transaction_router.put("/{recurring_transaction_id}", response_model=RecurringTransactionResponse)
def edit_recurring_transaction(recurring_transaction_id: int, data: RecurringTransactionUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    recurring_transaction = db.query(RecurringTransaction).filter(
        RecurringTransaction.id == recurring_transaction_id,
        RecurringTransaction.user_id == current_user.id
    ).first()

    if not recurring_transaction:
        raise HTTPException(status_code=404, detail="Recurring transaction not found")

    try:
        result = update_recurring_transaction(db, recurring_transaction, data)

        if result is None:
            raise HTTPException(status_code=400, detail="No recurring transaction details provided")

        return result
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@recurring_transaction_router.patch("/{recurring_transaction_id}/status", response_model=RecurringTransactionResponse)
def change_recurring_transaction_status(recurring_transaction_id: int, data: RecurringTransactionStatusUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    recurring_transaction = db.query(RecurringTransaction).filter(
        RecurringTransaction.id == recurring_transaction_id,
        RecurringTransaction.user_id == current_user.id
    ).first()

    if not recurring_transaction:
        raise HTTPException(status_code=404, detail="Recurring transaction not found")

    return update_recurring_transaction_status(db, recurring_transaction, data.is_active)


@recurring_transaction_router.delete("/{recurring_transaction_id}", status_code=204)
def remove_recurring_transaction(recurring_transaction_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    recurring_transaction = db.query(RecurringTransaction).filter(
        RecurringTransaction.id == recurring_transaction_id,
        RecurringTransaction.user_id == current_user.id
    ).first()

    if not recurring_transaction:
        raise HTTPException(status_code=404, detail="Recurring transaction not found")

    delete_recurring_transaction(db, recurring_transaction)
    return Response(status_code=204)
    

# EXPENSE TAGS

@expense_tag_router.get("/", response_model=list[ExpenseTagResponse])
def read_expense_tags(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_expense_tags(db, current_user.id)


@expense_tag_router.get("/{tag_id}", response_model=ExpenseTagResponse)
def read_expense_tag(tag_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    tag = get_expense_tag(db, current_user.id, tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    return tag


@expense_tag_router.post("/", response_model=ExpenseTagResponse, status_code=201)
def add_expense_tag(data: ExpenseTagCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        return create_expense_tag(db, current_user.id, data)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@expense_tag_router.put("/{tag_id}", response_model=ExpenseTagResponse)
def edit_expense_tag(tag_id: int, data: ExpenseTagUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    tag = get_expense_tag(db, current_user.id, tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    try:
        result = update_expense_tag(db, tag, data)
        if result is None:
            raise HTTPException(status_code=400, detail="No tag details provided")
        return result
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@expense_tag_router.delete("/{tag_id}", status_code=204)
def remove_expense_tag(tag_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    tag = get_expense_tag(db, current_user.id, tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    delete_expense_tag(db, tag)

# EXPENSE OVERVIEW
@expense_overview_router.get("/", response_model=ExpenseOverviewResponse)
def read_expense_overview(
    month: int = Query(..., ge=1, le=12),
    year: int = Query(..., ge=2000, le=2100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    today = date.today()
    if (year, month) > (today.year, today.month):
        raise HTTPException(status_code=400, detail="Future months are not allowed")
    sync_due_recurring_transactions(db, current_user.id)
    return get_expense_overview(db, current_user.id, month, year)


# EXPENSE TRANSACTION
@transaction_router.get("/summary/", response_model=TransactionSummaryResponse)
def read_transaction_summary(
    month: int = Query(..., ge=1, le=12),
    year: int = Query(..., ge=2000, le=2100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    today = date.today()
    if (year, month) > (today.year, today.month):
        raise HTTPException(status_code=400, detail="Future months are not allowed")
    sync_due_recurring_transactions(db, current_user.id)
    return get_transaction_summary(db, current_user.id, month, year)


@transaction_router.get("/", response_model=TransactionListResponse)
def read_transactions(
    month: int = Query(..., ge=1, le=12),
    year: int = Query(..., ge=2000, le=2100),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=50),
    transaction_type: str | None = Query(None),
    account_id: int | None = Query(None),
    account_type: str | None = Query(None),
    category_id: int | None = Query(None),
    payment_method_id: int | None = Query(None),
    tag_id: int | None = Query(None),
    source: str | None = Query(None),
    status: str | None = Query(None),
    search: str | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    today = date.today()
    if (year, month) > (today.year, today.month):
        raise HTTPException(status_code=400, detail="Future months are not allowed")
    sync_due_recurring_transactions(db, current_user.id)
    return get_transactions(
        db, current_user.id, month, year, skip, limit,
        transaction_type=transaction_type,
        account_id=account_id,
        account_type=account_type,
        category_id=category_id,
        payment_method_id=payment_method_id,
        tag_id=tag_id,
        source=source,
        status=status,
        search=search
    )


@transaction_router.put("/{transaction_id}/", response_model=TransactionItemResponse)
def edit_transaction(
    transaction_id: int,
    data: TransactionUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return update_transaction(db, current_user.id, transaction_id, data)
    except ValueError as error:
        status_code = 404 if str(error) == "Transaction not found" else 400
        raise HTTPException(status_code=status_code, detail=str(error))

@transaction_router.post("/", response_model=TransactionItemResponse, status_code=201)
def add_transaction(
    data: TransactionCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return create_transaction(db, current_user.id, data)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

@transaction_router.delete("/{transaction_id}/")
def remove_transaction(
    transaction_id: int,
    is_transfer: bool = Query(False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        delete_transaction(db, current_user.id, transaction_id, is_transfer=is_transfer)
        return {"message": "Deleted successfully"}
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))


#Notes

# NOTES - RECENT

@notes_recent_router.get("/recent", response_model=NoteListResponse)
def read_recent_notes(
    q: str | None = Query(None),
    collection_filter: str | None = Query(None, alias="filter"),
    folder_id: int | None = Query(None),
    tag_id: int | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_recent_notes(
        db=db,
        user_id=current_user.id,
        q=q,
        collection_filter=collection_filter,
        folder_id=folder_id,
        tag_id=tag_id,
        skip=skip,
        limit=limit,
    )


@notes_recent_router.get("/{note_id}", response_model=NoteDetailOut)
def read_note_detail(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_note_detail(db, current_user.id, note_id)


@notes_recent_router.post("/", response_model=NoteDetailOut, status_code=201)
def add_note(
    data: NoteCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return create_note(db, current_user.id, data)


@notes_recent_router.put("/{note_id}", response_model=NoteDetailOut)
def edit_note(
    note_id: int,
    data: NoteUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return update_note(db, current_user.id, note_id, data)


@notes_recent_router.delete("/{note_id}")
def remove_note(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return delete_note(db, current_user.id, note_id)


#Notes Collection

# NOTES - COLLECTIONS

@notes_collection_router.get("/summary", response_model=CollectionSummaryOut)
def read_notes_collection_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_collection_summary(db, current_user.id)


@notes_collection_router.get("/folders", response_model=list[NoteFolderOut])
def read_note_folders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_folders(db, current_user.id)


@notes_collection_router.post("/folders", response_model=NoteFolderOut, status_code=201)
def add_note_folder(
    data: NoteFolderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return create_folder(db, current_user.id, data)


@notes_collection_router.put("/folders/{folder_id}", response_model=NoteFolderOut)
def edit_note_folder(
    folder_id: int,
    data: NoteFolderUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return update_folder(db, current_user.id, folder_id, data)


@notes_collection_router.delete("/folders/{folder_id}")
def remove_note_folder(
    folder_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return delete_folder(db, current_user.id, folder_id)


# NOTES - TAGS

@note_tag_router.get("/", response_model=list[NoteTagResponse])
def read_note_tags(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_note_tags(db, current_user.id)


@note_tag_router.get("/{tag_id}", response_model=NoteTagResponse)
def read_note_tag(
    tag_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tag = get_note_tag(db, current_user.id, tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    return tag


@note_tag_router.post("/", response_model=NoteTagResponse, status_code=201)
def add_note_tag(
    data: NoteTagCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return create_note_tag(db, current_user.id, data)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@note_tag_router.put("/{tag_id}", response_model=NoteTagResponse)
def edit_note_tag(
    tag_id: int,
    data: NoteTagUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tag = get_note_tag(db, current_user.id, tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    try:
        result = update_note_tag(db, tag, data)
        if result is None:
            raise HTTPException(status_code=400, detail="No tag details provided")
        return result
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@note_tag_router.delete("/{tag_id}", status_code=204)
def remove_note_tag(
    tag_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tag = get_note_tag(db, current_user.id, tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    delete_note_tag(db, tag)


# REGISTER ALL ROUTERS

router.include_router(auth_router)
router.include_router(dashboard_router)
router.include_router(account_router)
router.include_router(budget_router)
router.include_router(category_router)
router.include_router(payment_method_router)
router.include_router(recurring_transaction_router)
router.include_router(expense_tag_router)
router.include_router(expense_overview_router)
router.include_router(transaction_router)
router.include_router(notes_recent_router)
router.include_router(notes_collection_router)
router.include_router(note_tag_router)
