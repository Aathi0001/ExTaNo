"Use compact code formatting. Don't wrap a single statement, HTML element, or attribute across multiple lines. But maintain normal code block structure, with methods, conditions and loops formatted on separate lines."



How to use icons in other components?
There are two different situations.
A. Just displaying an icon
Suppose you want to display a wallet icon in the Accounts component.

Step 1: Import the component in account.ts.
import { AppIconsComponent } from '../../shared/app-icons';


Add it to the standalone component:
imports: [AppIconsComponent]


Step 2: Use it in account.html.
<app-icon name="wallet"></app-icon>


To customise its appearance:
<app-icon name="wallet" [width]="24" [height]="24" fill="none" stroke="currentColor" [strokeWidth]="2"></app-icon>


You don't need to load the JSON files manually. The icon component already uses the shared service.
B. Searching icons by name and tags
Suppose the Category component needs its icon selection search.

Step 1: Import the service.
import { AppIconsService, AppIconsComponent } from '../../shared/app-icons';


Step 2: Inject the service.
constructor(private iconService: AppIconsService) {}


Step 3: Load the data.
ngOnInit(): void {
    this.iconService.loadIcons().subscribe(() => {
        this.iconNames = this.iconService.getIconNames();
        this.cdr.detectChanges();
    });
}


Step 4: Search icons.
get filteredIcons(): string[] {
    return this.iconService.searchIcons(this.iconSearch);
}


Step 5: Display the results.
@for (icon of filteredIcons; track icon) {
    <button type="button" (click)="selectIcon(icon)">
        <app-icon [name]="icon"></app-icon>
        <span>{{ icon }}</span>
    </button>
}




NOTE_BLOCK_TYPES = {
    "paragraph",
    "heading_1",
    "heading_2",
    "heading_3",
    "bullet_list",
    "numbered_list",
    "quote",
    "code",
    "divider",
    "checklist",
    "table",
    "image",
    "file",
    "drawing",
    "audio",
    "video",
    "link",
    "callout",
}




Block type  Content storage
paragraph   Plain text
heading_1/2/3   Plain text
bullet_list JSON
numbered_list   JSON
quote   Plain text
code    Code text
divider NULL
checklist   NULL (items in NoteListItem)
table   JSON
image   NULL (file in NoteAttachment)
file    NULL (file in NoteAttachment)
drawing JSON
audio   NULL (file in NoteAttachment)
video   NULL (file in NoteAttachment)
link    JSON or URL
callout JSON
equation    LaTeX text






INSERT OR IGNORE INTO color_palettes (name, hex_code, color_type, position, is_active, created_at) VALUES
-- Notes (10)
('Dark Grey', '#3A3A3A', 'note', 0, 1, CURRENT_TIMESTAMP),
('White', '#FFFFFF', 'note', 1, 1, CURRENT_TIMESTAMP),
('Lavender', '#B39DDB', 'note', 2, 1, CURRENT_TIMESTAMP),
('Sky Blue', '#81D4FA', 'note', 3, 1, CURRENT_TIMESTAMP),
('Mint', '#80CBC4', 'note', 4, 1, CURRENT_TIMESTAMP),
('Sage', '#A5C9A5', 'note', 5, 1, CURRENT_TIMESTAMP),
('Peach', '#FFCCBC', 'note', 6, 1, CURRENT_TIMESTAMP),
('Rose', '#F48FB1', 'note', 7, 1, CURRENT_TIMESTAMP),
('Butter', '#FFF59D', 'note', 8, 1, CURRENT_TIMESTAMP),
('Slate', '#90A4AE', 'note', 9, 1, CURRENT_TIMESTAMP),

-- Folders (10)
('Blue', '#64B5F6', 'folder', 0, 1, CURRENT_TIMESTAMP),
('Purple', '#9575CD', 'folder', 1, 1, CURRENT_TIMESTAMP),
('Green', '#81C784', 'folder', 2, 1, CURRENT_TIMESTAMP),
('Orange', '#FFB74D', 'folder', 3, 1, CURRENT_TIMESTAMP),
('Pink', '#F06292', 'folder', 4, 1, CURRENT_TIMESTAMP),
('Grey', '#90A4AE', 'folder', 5, 1, CURRENT_TIMESTAMP),
('Teal', '#4DB6AC', 'folder', 6, 1, CURRENT_TIMESTAMP),
('Red', '#E57373', 'folder', 7, 1, CURRENT_TIMESTAMP),
('Indigo', '#7986CB', 'folder', 8, 1, CURRENT_TIMESTAMP),
('Lime', '#AED581', 'folder', 9, 1, CURRENT_TIMESTAMP),

-- Tags (12)
('Red', '#EF5350', 'tag', 0, 1, CURRENT_TIMESTAMP),
('Orange', '#FFA726', 'tag', 1, 1, CURRENT_TIMESTAMP),
('Yellow', '#FDD835', 'tag', 2, 1, CURRENT_TIMESTAMP),
('Green', '#66BB6A', 'tag', 3, 1, CURRENT_TIMESTAMP),
('Teal', '#26A69A', 'tag', 4, 1, CURRENT_TIMESTAMP),
('Blue', '#42A5F5', 'tag', 5, 1, CURRENT_TIMESTAMP),
('Purple', '#AB47BC', 'tag', 6, 1, CURRENT_TIMESTAMP),
('Pink', '#EC407A', 'tag', 7, 1, CURRENT_TIMESTAMP),
('Indigo', '#5C6BC0', 'tag', 8, 1, CURRENT_TIMESTAMP),
('Lime', '#9CCC65', 'tag', 9, 1, CURRENT_TIMESTAMP),
('Brown', '#8D6E63', 'tag', 10, 1, CURRENT_TIMESTAMP),
('Grey', '#78909C', 'tag', 11, 1, CURRENT_TIMESTAMP),

-- Categories (12)
('Crimson', '#E53935', 'category', 0, 1, CURRENT_TIMESTAMP),
('Coral', '#FF7043', 'category', 1, 1, CURRENT_TIMESTAMP),
('Amber', '#FFB300', 'category', 2, 1, CURRENT_TIMESTAMP),
('Forest Green', '#43A047', 'category', 3, 1, CURRENT_TIMESTAMP),
('Emerald', '#00A884', 'category', 4, 1, CURRENT_TIMESTAMP),
('Ocean Blue', '#1E88E5', 'category', 5, 1, CURRENT_TIMESTAMP),
('Royal Blue', '#3949AB', 'category', 6, 1, CURRENT_TIMESTAMP),
('Violet', '#8E24AA', 'category', 7, 1, CURRENT_TIMESTAMP),
('Magenta', '#D81B60', 'category', 8, 1, CURRENT_TIMESTAMP),
('Turquoise', '#00ACC1', 'category', 9, 1, CURRENT_TIMESTAMP),
('Olive', '#827717', 'category', 10, 1, CURRENT_TIMESTAMP),
('Brown', '#795548', 'category', 11, 1, CURRENT_TIMESTAMP),

-- Accounts (10)
('Emerald', '#2EAD72', 'account', 0, 1, CURRENT_TIMESTAMP),
('Blue', '#3985D6', 'account', 1, 1, CURRENT_TIMESTAMP),
('Violet', '#8967CE', 'account', 2, 1, CURRENT_TIMESTAMP),
('Amber', '#D99A32', 'account', 3, 1, CURRENT_TIMESTAMP),
('Rose', '#D66A83', 'account', 4, 1, CURRENT_TIMESTAMP),
('Slate', '#718096', 'account', 5, 1, CURRENT_TIMESTAMP),
('Teal', '#269C9C', 'account', 6, 1, CURRENT_TIMESTAMP),
('Coral', '#E47759', 'account', 7, 1, CURRENT_TIMESTAMP),
('Indigo', '#5967B1', 'account', 8, 1, CURRENT_TIMESTAMP),
('Olive', '#8B9950', 'account', 9, 1, CURRENT_TIMESTAMP),

-- Payment Methods (10)
('Blue', '#4285D4', 'payment_method', 0, 1, CURRENT_TIMESTAMP),
('Green', '#34A853', 'payment_method', 1, 1, CURRENT_TIMESTAMP),
('Purple', '#9575CD', 'payment_method', 2, 1, CURRENT_TIMESTAMP),
('Orange', '#F2994A', 'payment_method', 3, 1, CURRENT_TIMESTAMP),
('Teal', '#26A69A', 'payment_method', 4, 1, CURRENT_TIMESTAMP),
('Grey', '#78909C', 'payment_method', 5, 1, CURRENT_TIMESTAMP),
('Red', '#E57373', 'payment_method', 6, 1, CURRENT_TIMESTAMP),
('Pink', '#EC407A', 'payment_method', 7, 1, CURRENT_TIMESTAMP),
('Indigo', '#5C6BC0', 'payment_method', 8, 1, CURRENT_TIMESTAMP),
('Cyan', '#26C6DA', 'payment_method', 9, 1, CURRENT_TIMESTAMP);







DEFAULT_USER_SETTINGS = [
    {"setting_key": "theme", "setting_value": "system"},
    {"setting_key": "language", "setting_value": "en"},
    {"setting_key": "currency", "setting_value": "INR"},
    {"setting_key": "date_format", "setting_value": "DD-MM-YYYY"},
    {"setting_key": "time_format", "setting_value": "12"},
    {"setting_key": "notifications_enabled", "setting_value": "true"},
]

DEFAULT_APP_SETTINGS = [
    {
        "setting_key": "app_name",
        "setting_value": "ExTaNo",
        "description": "Application name"
    },
    {
        "setting_key": "app_version",
        "setting_value": "1.0.0",
        "description": "Current application version"
    },
    {
        "setting_key": "maintenance_mode",
        "setting_value": "false",
        "description": "Application maintenance status"
    }
]


















def seed_user_defaults(db, user_id):
    colors = seed_palette(db)
    db.flush()

    account = seed_account(db, user_id, colors)
    seed_categories(db, user_id, colors)
    seed_payment_methods(db, user_id, account, colors)






from contextlib import asynccontextmanager

from fastapi import FastAPI
from app.utils.seed_data import initialize_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(lifespan=lifespan)







from app.utils.enums import TransactionType, get_options

transaction_types = get_options(TransactionType)























from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.expense import Budget, BudgetCategory, Category, Transaction
from app.schemas.expense import BudgetCreate, BudgetUpdate
from app.utils.enum import BudgetPeriodType, TransactionStatus, TransactionType


def _calc_pct(spent: Decimal, limit: Decimal) -> float:
    return round(float((spent / limit) * 100), 2) if limit > 0 else 0.0


def _next_period_dates(period_type: str, start: date, end: date) -> tuple[date, date]:
    next_start = end + timedelta(days=1)
    if period_type == BudgetPeriodType.MONTHLY.value:
        next_month = (next_start.replace(day=28) + timedelta(days=4)).replace(day=1)
        return next_start, next_month - timedelta(days=1)
    if period_type == BudgetPeriodType.QUARTERLY.value:
        return next_start, next_start + timedelta(days=90)
    if period_type == BudgetPeriodType.YEARLY.value:
        try:
            return next_start, next_start.replace(year=next_start.year + 1) - timedelta(days=1)
        except ValueError:
            return next_start, next_start + timedelta(days=364)
    duration = (end - start).days
    return next_start, next_start + timedelta(days=duration)


def _compute_spent_by_category(db: Session, budget: Budget) -> tuple[Decimal, dict[int, Decimal]]:
    rows = db.execute(
        select(Transaction.category_id, func.coalesce(func.sum(Transaction.amount), 0))
        .where(
            Transaction.user_id == budget.user_id,
            Transaction.transaction_type == TransactionType.EXPENSE.value,
            Transaction.status == TransactionStatus.COMPLETED.value,
            func.date(Transaction.transaction_date) >= budget.start_date,
            func.date(Transaction.transaction_date) <= budget.end_date,
        )
        .group_by(Transaction.category_id)
    ).all()

    by_cat: dict[int, Decimal] = {}
    total = Decimal("0.00")
    for cat_id, amt in rows:
        dec_amt = Decimal(str(amt))
        total += dec_amt
        if cat_id is not None:
            by_cat[cat_id] = dec_amt
    return total, by_cat


def recalculate_budget_snapshot(db: Session, budget: Budget, commit: bool = False) -> Budget:
    """Common helper: updates spent/remaining snapshot for a budget & its categories."""
    total_spent, by_cat = _compute_spent_by_category(db, budget)
    budget.spent_amount = total_spent
    budget.remaining_amount = budget.amount - total_spent

    b_cats = db.scalars(select(BudgetCategory).where(BudgetCategory.budget_id == budget.id)).all()
    for bc in b_cats:
        bc.spent_amount = by_cat.get(bc.category_id, Decimal("0.00"))

    if commit:
        db.commit()
        db.refresh(budget)
    return budget


def recalculate_closed_budgets_for_dates(db: Session, user_id: int, dates: list[date]) -> None:
    """Call this from Transaction add / edit / delete with the affected transaction_date(s)."""
    valid_dates = [d for d in dates if d is not None]
    if not valid_dates:
        return
    min_d, max_d = min(valid_dates), max(valid_dates)
    budgets = db.scalars(
        select(Budget).where(
            Budget.user_id == user_id,
            Budget.is_closed == True,
            Budget.start_date <= max_d,
            Budget.end_date >= min_d,
        )
    ).all()
    for budget in budgets:
        if any(budget.start_date <= d <= budget.end_date for d in valid_dates):
            recalculate_budget_snapshot(db, budget, commit=False)


def sync_ended_budgets(db: Session, user_id: int) -> None:
    """Call this when opening Dashboard or Budgets list to close ended budgets & repeat."""
    today = date.today()
    ended = db.scalars(
        select(Budget).where(
            Budget.user_id == user_id,
            Budget.is_closed == False,
            Budget.end_date < today,
        )
    ).all()
    if not ended:
        return

    now = datetime.now(timezone.utc)
    for b in ended:
        recalculate_budget_snapshot(db, b, commit=False)
        b.is_closed = True
        b.closed_at = now

        if b.repeat:
            exists_child = db.scalar(select(Budget.id).where(Budget.parent_budget_id == b.id))
            if not exists_child:
                next_start, next_end = _next_period_dates(b.period_type, b.start_date, b.end_date)
                new_b = Budget(
                    user_id=b.user_id,
                    parent_budget_id=b.id,
                    name=b.name,
                    amount=b.amount,
                    period_type=b.period_type,
                    start_date=next_start,
                    end_date=next_end,
                    repeat=True,
                    description=b.description,
                    is_active=True,
                )
                db.add(new_b)
                db.flush()
                old_cats = db.scalars(select(BudgetCategory).where(BudgetCategory.budget_id == b.id)).all()
                for oc in old_cats:
                    db.add(BudgetCategory(
                        budget_id=new_b.id,
                        category_id=oc.category_id,
                        allocated_amount=oc.allocated_amount,
                    ))
    db.commit()


def _to_out(db: Session, budget: Budget) -> dict:
    if budget.is_closed and budget.spent_amount is not None:
        total_spent = budget.spent_amount
        use_snapshot = True
        by_cat: dict[int, Decimal] = {}
    else:
        total_spent, by_cat = _compute_spent_by_category(db, budget)
        use_snapshot = False

    remaining = budget.amount - total_spent
    rows = db.execute(
        select(BudgetCategory, Category.name)
        .join(Category, BudgetCategory.category_id == Category.id)
        .where(BudgetCategory.budget_id == budget.id)
    ).all()

    categories_out = []
    for bc, cat_name in rows:
        cat_spent = (bc.spent_amount or Decimal("0.00")) if use_snapshot else by_cat.get(bc.category_id, Decimal("0.00"))
        categories_out.append({
            "id": bc.id,
            "category_id": bc.category_id,
            "category_name": cat_name,
            "allocated_amount": bc.allocated_amount,
            "spent_amount": cat_spent,
            "remaining_amount": bc.allocated_amount - cat_spent,
            "spent_percentage": _calc_pct(cat_spent, bc.allocated_amount),
        })

    return {
        "id": budget.id,
        "user_id": budget.user_id,
        "parent_budget_id": budget.parent_budget_id,
        "name": budget.name,
        "amount": budget.amount,
        "period_type": budget.period_type,
        "start_date": budget.start_date,
        "end_date": budget.end_date,
        "repeat": budget.repeat,
        "spent_amount": total_spent,
        "remaining_amount": remaining,
        "spent_percentage": _calc_pct(total_spent, budget.amount),
        "is_closed": budget.is_closed,
        "closed_at": budget.closed_at,
        "description": budget.description,
        "is_active": budget.is_active,
        "created_at": budget.created_at,
        "updated_at": budget.updated_at,
        "categories": categories_out,
    }


def list_budgets(db: Session, user_id: int) -> list[dict]:
    sync_ended_budgets(db, user_id)
    budgets = db.scalars(
        select(Budget).where(Budget.user_id == user_id).order_by(Budget.is_closed.asc(), Budget.start_date.desc())
    ).all()
    return [_to_out(db, b) for b in budgets]


def get_budget(db: Session, user_id: int, budget_id: int) -> dict:
    budget = db.scalar(select(Budget).where(Budget.id == budget_id, Budget.user_id == user_id))
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    return _to_out(db, budget)


def create_budget(db: Session, user_id: int, payload: BudgetCreate) -> dict:
    budget = Budget(
        user_id=user_id,
        name=payload.name.strip(),
        amount=payload.amount,
        period_type=payload.period_type.value,
        start_date=payload.start_date,
        end_date=payload.end_date,
        repeat=payload.repeat,
        description=payload.description,
        is_active=True,
    )
    db.add(budget)
    db.flush()

    for c in payload.categories:
        db.add(BudgetCategory(
            budget_id=budget.id,
            category_id=c.category_id,
            allocated_amount=c.allocated_amount,
        ))
    db.commit()
    db.refresh(budget)
    return _to_out(db, budget)


def update_budget(db: Session, user_id: int, budget_id: int, payload: BudgetUpdate) -> dict:
    budget = db.scalar(select(Budget).where(Budget.id == budget_id, Budget.user_id == user_id))
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")

    data = payload.model_dump(exclude_unset=True)
    locked_fields = {"amount", "period_type", "start_date", "end_date", "categories"}
    if budget.is_closed and any(f in data for f in locked_fields):
        raise HTTPException(status_code=400, detail="Cannot edit amounts, dates, or categories of a closed budget")

    new_start = data.get("start_date", budget.start_date)
    new_end = data.get("end_date", budget.end_date)
    if new_end < new_start or (new_end - new_start).days + 1 > 366:
        raise HTTPException(status_code=400, detail="Budget period must be between 1 and 366 days")

    categories = data.pop("categories", None)
    if "period_type" in data and data["period_type"] is not None:
        data["period_type"] = data["period_type"].value
    if "name" in data and data["name"] is not None:
        data["name"] = data["name"].strip()

    for key, value in data.items():
        setattr(budget, key, value)

    if categories is not None:
        db.query(BudgetCategory).filter(BudgetCategory.budget_id == budget.id).delete()
        for c in categories:
            db.add(BudgetCategory(
                budget_id=budget.id,
                category_id=c["category_id"],
                allocated_amount=c["allocated_amount"],
            ))

    db.commit()
    db.refresh(budget)
    return _to_out(db, budget)


def delete_budget(db: Session, user_id: int, budget_id: int) -> None:
    budget = db.scalar(select(Budget).where(Budget.id == budget_id, Budget.user_id == user_id))
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    db.delete(budget)
    db.commit()


    from datetime import date
from fastapi import Query

@router.get("/budgets", response_model=BudgetListResponse)
def read_budgets(
    year: int = Query(default_factory=lambda: date.today().year, ge=2000, le=2100),
    month: int | None = Query(default=None, ge=1, le=12),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_budgets(db, current_user.id, year, month)













1. Dashboard opening: what should happen?
When the dashboard loads, we need to check both systems.

The order matters:
1. Recurring Transactions

Generate all due transactions that haven't been generated yet.

2. Budget recalculation

Update budget spending snapshots affected by the generated transactions.

3. Budget period synchronization

Close ended budgets and create the next periods for repeating budgets.

4. Load dashboard data

Return the updated dashboard information.


This avoids calculating budget snapshots before recurring transactions have been generated.
