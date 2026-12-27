
import random
from datetime import datetime, date, timedelta, timezone
from decimal import Decimal
from pathlib import Path

from sqlalchemy import create_engine, select, func, event
from sqlalchemy.orm import sessionmaker

from app.databases.base import Base

# Import models so SQLAlchemy registers all tables.
import app.models.core
import app.models.expense
import app.models.notea
import app.models.task


# --------------------------------------------------
# 1. DATABASE CONFIGURATION
# --------------------------------------------------

DATABASE_URL = "sqlite:///./extano.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

@event.listens_for(engine, "connect")
def enable_foreign_keys(connection, record):
    cursor = connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


Base.metadata.create_all(bind=engine)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

random.seed(42)

db = SessionLocal()


# --------------------------------------------------
# 2. HELPER FUNCTIONS
# --------------------------------------------------

now = datetime.now(timezone.utc)
today = date.today()


def table(name):
    return Base.metadata.tables[name]

#def insert_row(table_name, **values):
 #   return session.execute(Base.metadata.tables[table_name].insert().values(**values)).inserted_primary_key[0]
def insert_row(table_name, **values):
    result = db.execute(table(table_name).insert().values(**values))
    return result.inserted_primary_key[0]


def money(value):
    return Decimal(str(value)).quantize(Decimal("0.01"))


def random_datetime(days_back=180):
    return now - timedelta(days=random.randint(0, days_back), hours=random.randint(0, 23))


def random_date(days_back=180):
    return today - timedelta(days=random.randint(0, days_back))


def add_months(value, months):
    month = value.month - 1 + months
    year = value.year + month // 12
    month = month % 12 + 1
    return date(year, month, min(value.day, 28))


def get_existing_user():
    users = table("users")
    username_column = users.c.username

    username = input("Enter your registered ExTaNo username: ").strip()

    if not username:
        raise ValueError("Username cannot be empty.")

    return db.execute(
        select(users.c.id).where(username_column == username)
    ).scalar_one_or_none()


# --------------------------------------------------
# 3. FIND USER AND CHECK DUPLICATES
# --------------------------------------------------

try:
    user_id = get_existing_user()

    if user_id is None:
        raise ValueError("User not found. Register an account first.")

    existing_demo = db.execute(
        select(table("accounts").c.id).where(
            table("accounts").c.user_id == user_id,
            table("accounts").c.name == "Demo Cash Wallet"
        )
    ).first()

    if existing_demo:
        print("\nDemo data already exists for this user.")
        print("No duplicate records were inserted.")
        raise SystemExit

    print(f"\nPreparing demo data for user ID: {user_id}")


    # --------------------------------------------------
    # 4. EXPENSE ACCOUNTS
    # --------------------------------------------------

    account_data = [
        ("Demo Cash Wallet", "cash", 5000),
        ("Main Bank Account", "bank", 35000),
        ("Savings Account", "bank", 75000),
        ("Credit Card", "credit_card", 15000),
        ("Emergency Fund", "bank", 25000)
    ]

    accounts = {}

    for name, account_type, balance in account_data:
        accounts[name] = insert_row(
            "accounts",
            user_id=user_id,
            name=name,
            account_type=account_type,
            initial_amount=money(balance),
            currency="INR",
            description=f"Demo account - {name}",
            is_active=True
        )

    account_ids = list(accounts.values())


    # --------------------------------------------------
    # 5. EXPENSE CATEGORIES
    # --------------------------------------------------

    category_data = [
        ("Food", "expense", "utensils", "#F59E0B"),
        ("Groceries", "expense", "shopping-basket", "#22C55E"),
        ("Transport", "expense", "car-front", "#60A5FA"),
        ("Shopping", "expense", "shopping-bag", "#E879F9"),
        ("Health", "expense", "heart-pulse", "#F87171"),
        ("Education", "expense", "graduation-cap", "#A78BFA"),
        ("Entertainment", "expense", "clapperboard", "#FB923C"),
        ("Bills", "expense", "receipt", "#FACC15"),
        ("Travel", "expense", "plane", "#38BDF8"),
        ("Rent", "expense", "house", "#C084FC"),
        ("Subscriptions", "expense", "repeat", "#94A3B8"),
        ("Personal Care", "expense", "sparkles", "#F472B6"),
        ("Fuel", "expense", "fuel", "#F97316"),
        ("Utilities", "expense", "zap", "#EAB308"),
        ("Insurance", "expense", "shield-check", "#34D399"),
        ("Salary", "income", "wallet", "#22C55E"),
        ("Freelance", "income", "laptop", "#60A5FA"),
        ("Investment Returns", "income", "chart-no-axes-combined", "#A78BFA"),
        ("Gift", "income", "gift", "#F472B6"),
        ("Other Income", "income", "circle-dollar-sign", "#94A3B8")
    ]

    categories = {}

    for name, category_type, icon, color in category_data:
        categories[name] = insert_row(
            "categories",
            user_id=user_id,
            name=name,
            category_type=category_type,
            icon=icon,
            background_color=color,
            description=f"Demo {category_type} category: {name}",
            is_active=True
        )


    # --------------------------------------------------
    # 6. PAYMENT METHODS
    # --------------------------------------------------

    payment_data = [
        ("Cash", "cash", accounts["Demo Cash Wallet"]),
        ("UPI", "upi", accounts["Main Bank Account"]),
        ("Debit Card", "debit_card", accounts["Main Bank Account"]),
        ("Credit Card", "credit_card", accounts["Credit Card"]),
        ("Net Banking", "net_banking", accounts["Main Bank Account"]),
        ("Bank Transfer", "bank_transfer", accounts["Savings Account"]),
        ("Wallet", "wallet", accounts["Demo Cash Wallet"]),
        ("Other", "other", None)
    ]

    payment_methods = {}

    for name, method_type, account_id in payment_data:
        payment_methods[name] = insert_row(
            "payment_methods",
            user_id=user_id,
            name=name,
            method_type=method_type,
            account_id=account_id,
            description=f"Demo payment method - {name}",
            is_active=True
        )


    # --------------------------------------------------
    # 7. EXPENSE TAGS
    # --------------------------------------------------

    expense_tag_names = [
        ("Essential", "#22C55E"),
        ("Personal", "#60A5FA"),
        ("Family", "#A78BFA"),
        ("Work", "#F59E0B"),
        ("Monthly", "#94A3B8"),
        ("One-time", "#F472B6"),
        ("Online", "#38BDF8"),
        ("Cash", "#FB923C"),
        ("Important", "#EF4444"),
        ("Recurring", "#14B8A6")
    ]

    expense_tags = {}

    for name, color in expense_tag_names:
        expense_tags[name] = insert_row(
            "expense_tags",
            user_id=user_id,
            name=name,
            color=color
        )


    # --------------------------------------------------
    # 8. TRANSACTIONS
    # --------------------------------------------------

    transaction_ids = []

    expense_examples = [
        ("Lunch", "Food", 180),
        ("Weekly groceries", "Groceries", 1250),
        ("Bus ticket", "Transport", 45),
        ("Online shopping", "Shopping", 1899),
        ("Medical checkup", "Health", 850),
        ("Course subscription", "Education", 999),
        ("Movie tickets", "Entertainment", 450),
        ("Electricity bill", "Bills", 1450),
        ("Weekend trip", "Travel", 3200),
        ("Monthly rent", "Rent", 8500),
        ("Music subscription", "Subscriptions", 119),
        ("Haircut", "Personal Care", 250),
        ("Petrol", "Fuel", 1200),
        ("Internet bill", "Utilities", 799),
        ("Insurance premium", "Insurance", 2200)
    ]

    income_examples = [
        ("Monthly salary", "Salary", 30000),
        ("Freelance project", "Freelance", 5000),
        ("Investment return", "Investment Returns", 1800),
        ("Birthday gift", "Gift", 2000),
        ("Other income", "Other Income", 750)
    ]

    for i in range(50):
        is_income = i % 5 == 0

        if is_income:
            title, category_name, amount = random.choice(income_examples)
            transaction_type = "income"
        else:
            title, category_name, amount = random.choice(expense_examples)
            transaction_type = "expense"

        account_id = random.choice(account_ids)
        payment_name = random.choice(list(payment_methods.keys()))
        transaction_date = random_datetime()

        transaction_id = insert_row(
            "transactions",
            user_id=user_id,
            title=title,
            transaction_type=transaction_type,
            amount=money(amount + random.randint(0, 500)),
            category_id=categories[category_name],
            account_id=account_id,
            payment_method_id=payment_methods[payment_name],
            transaction_date=transaction_date,
            description=f"Sample {transaction_type} transaction for dashboard testing.",
            reference_number=f"DEMO-TXN-{i + 1:04d}",
            status="completed"
        )

        transaction_ids.append(transaction_id)

        selected_tags = random.sample(list(expense_tags.values()), k=random.randint(1, 2))

        for tag_id in selected_tags:
            insert_row(
                "expense_tag_mapping",
                user_id=user_id,
                transaction_id=transaction_id,
                tag_id=tag_id
            )


    # --------------------------------------------------
    # 9. ACCOUNT TRANSFERS
    # --------------------------------------------------

    for i in range(10):
        from_account, to_account = random.sample(account_ids, 2)

        insert_row(
            "transfers",
            user_id=user_id,
            from_account_id=from_account,
            to_account_id=to_account,
            amount=money(random.randint(500, 10000)),
            transfer_date=random_datetime(),
            description="Demo transfer between personal accounts.",
            reference_number=f"DEMO-TRF-{i + 1:04d}",
            status="completed"
        )


    # --------------------------------------------------
    # 10. BUDGETS AND BUDGET CATEGORIES
    # --------------------------------------------------

    budget_names = [
        "Monthly Essentials",
        "Food and Groceries",
        "Travel Budget",
        "Shopping Budget",
        "Personal Expenses",
        "Monthly Savings Plan"
    ]

    budget_categories = [
        ["Food", "Groceries", "Transport", "Bills"],
        ["Food", "Groceries"],
        ["Travel", "Transport", "Fuel"],
        ["Shopping", "Entertainment"],
        ["Health", "Personal Care", "Subscriptions"],
        ["Education", "Insurance"]
    ]

    budget_amounts = [15000, 6000, 8000, 5000, 4000, 10000]

    for i, name in enumerate(budget_names):
        start_date = today.replace(day=1)
        end_date = add_months(start_date, 1) - timedelta(days=1)

        budget_id = insert_row(
            "budgets",
            user_id=user_id,
            name=name,
            amount=money(budget_amounts[i]),
            period_type="monthly",
            start_date=start_date,
            end_date=end_date,
            description=f"Demo budget - {name}",
            is_active=True
        )

        selected_categories = budget_categories[i]
        allocation = budget_amounts[i] / len(selected_categories)

        for category_name in selected_categories:
            insert_row(
                "budget_categories",
                user_id=user_id,
                budget_id=budget_id,
                category_id=categories[category_name],
                allocated_amount=money(allocation)
            )


    # --------------------------------------------------
    # 11. RECURRING TRANSACTIONS
    # --------------------------------------------------

    recurring_data = [
        ("House Rent", "expense", 8500, "Rent", "monthly"),
        ("Internet Subscription", "expense", 799, "Utilities", "monthly"),
        ("Music Subscription", "expense", 119, "Subscriptions", "monthly"),
        ("Insurance Premium", "expense", 2200, "Insurance", "monthly"),
        ("Monthly Salary", "income", 30000, "Salary", "monthly"),
        ("Weekly Groceries", "expense", 1500, "Groceries", "weekly"),
        ("Course Subscription", "expense", 999, "Education", "monthly"),
        ("Freelance Retainer", "income", 5000, "Freelance", "monthly")
    ]

    for i, (title, transaction_type, amount, category_name, frequency) in enumerate(recurring_data):
        start_date = today - timedelta(days=30)
        next_due_date = today + timedelta(days=(i + 1) * 3)

        insert_row(
            "recurring_transactions",
            user_id=user_id,
            title=title,
            transaction_type=transaction_type,
            amount=money(amount),
            category_id=categories[category_name],
            account_id=account_ids[i % len(account_ids)],
            payment_method_id=list(payment_methods.values())[i % len(payment_methods)],
            frequency=frequency,
            start_date=start_date,
            end_date=None,
            next_due_date=next_due_date,
            description=f"Demo recurring transaction - {title}",
            is_active=True
        )


    # --------------------------------------------------
    # 12. NOTE GROUPS
    # --------------------------------------------------

    group_data = [
        ("Personal", "Personal thoughts and information", "#E6F463"),
        ("Work", "Work-related notes and planning", "#60A5FA"),
        ("Learning", "Study notes and technical learning", "#A78BFA"),
        ("Projects", "Project planning and development", "#F59E0B"),
        ("Ideas", "Ideas and future plans", "#F472B6")
    ]

    note_groups = {}

    for name, description, color in group_data:
        note_groups[name] = insert_row(
            "note_groups",
            user_id=user_id,
            name=name,
            description=description,
            color=color,
            position=len(note_groups),
            is_locked=False,
            is_archived=False
        )


    # --------------------------------------------------
    # 13. NOTE FOLDERS
    # --------------------------------------------------

    folder_data = [
        ("Daily Journal", "Personal", "Daily thoughts and activities"),
        ("Goals", "Personal", "Personal goals and plans"),
        ("Office Work", "Work", "Office-related notes"),
        ("Meetings", "Work", "Meeting records"),
        ("Python", "Learning", "Python learning notes"),
        ("Angular", "Learning", "Angular learning notes"),
        ("Backend", "Projects", "Backend development notes"),
        ("Frontend", "Projects", "Frontend development notes"),
        ("App Ideas", "Ideas", "Application ideas"),
        ("Future Plans", "Ideas", "Future plans and improvements")
    ]

    folders = {}

    for name, group_name, description in folder_data:
        folders[name] = insert_row(
            "note_folders",
            user_id=user_id,
            group_id=note_groups[group_name],
            parent_id=None,
            name=name,
            description=description,
            color=None,
            position=len(folders),
            is_locked=False,
            is_archived=False,
            is_deleted=False
        )


    # --------------------------------------------------
    # 14. NOTE TAGS
    # --------------------------------------------------

    note_tag_data = [
        ("Important", "#EF4444"),
        ("Ideas", "#F472B6"),
        ("Work", "#60A5FA"),
        ("Personal", "#E6F463"),
        ("Learning", "#A78BFA"),
        ("Reference", "#94A3B8"),
        ("Meeting", "#F59E0B"),
        ("Project", "#22C55E"),
        ("Todo", "#FB923C"),
        ("Draft", "#38BDF8")
    ]

    note_tags = {}

    for name, color in note_tag_data:
        note_tags[name] = insert_row(
            "note_tags",
            user_id=user_id,
            name=name,
            color=color
        )


    # --------------------------------------------------
    # 15. NOTES AND NOTE BLOCKS
    # --------------------------------------------------

    note_examples = [
        ("Weekly Goals", "Personal", "Goals", "text"),
        ("Daily Journal", "Personal", "Daily Journal", "text"),
        ("Monthly Expenses Review", "Personal", "Daily Journal", "checklist"),
        ("Office Tasks", "Work", "Office Work", "checklist"),
        ("Project Meeting Notes", "Work", "Meetings", "meeting"),
        ("Team Discussion", "Work", "Meetings", "text"),
        ("Python Basics", "Learning", "Python", "text"),
        ("Python Practice", "Learning", "Python", "checklist"),
        ("Angular Components", "Learning", "Angular", "text"),
        ("Angular Forms", "Learning", "Angular", "text"),
        ("API Design", "Projects", "Backend", "text"),
        ("Database Structure", "Projects", "Backend", "text"),
        ("UI Design Ideas", "Projects", "Frontend", "text"),
        ("Dashboard Layout", "Projects", "Frontend", "checklist"),
        ("Personal App Idea", "Ideas", "App Ideas", "text"),
        ("Finance App Features", "Ideas", "App Ideas", "checklist"),
        ("Future Learning Plan", "Ideas", "Future Plans", "checklist"),
        ("Reading List", "Personal", "Goals", "checklist"),
        ("Work Schedule", "Work", "Office Work", "text"),
        ("Important References", "Learning", "Python", "text"),
        ("Project Roadmap", "Projects", "Backend", "checklist"),
        ("Weekend Plans", "Personal", "Daily Journal", "text")
    ]

    note_ids = []

    checklist_examples = [
        "Review the requirements",
        "Complete the first draft",
        "Test the implementation",
        "Update the documentation",
        "Review the final result"
    ]

    for i, (title, group_name, folder_name, note_type) in enumerate(note_examples):
        note_id = insert_row(
            "notes",
            user_id=user_id,
            folder_id=folders[folder_name],
            group_id=note_groups[group_name],
            title=title,
            note_type=note_type,
            color=random.choice(["#E6F463", "#60A5FA", "#A78BFA", "#F59E0B", "#F472B6"]),
            position=i,
            is_pinned=i < 4,
            is_locked=False,
            is_archived=False,
            is_deleted=False
        )

        note_ids.append(note_id)

        block_type = "checklist" if note_type == "checklist" else "text"

        insert_row(
            "note_blocks",
            user_id=user_id,
            note_id=note_id,
            block_type="heading",
            content=title,
            position=0
        )

        block_id = insert_row(
            "note_blocks",
            user_id=user_id,
            note_id=note_id,
            block_type=block_type,
            content=f"Sample content for {title}. This note is included for dashboard and notes module testing.",
            position=1
        )

        if note_type == "checklist":
            for j, content in enumerate(checklist_examples[:random.randint(2, 5)]):
                insert_row(
                    "note_list_items",
                    user_id=user_id,
                    block_id=block_id,
                    content=content,
                    is_completed=random.choice([True, False]),
                    position=j
                )

        selected_tags = random.sample(list(note_tags.values()), k=2)

        for tag_id in selected_tags:
            insert_row(
                "note_tag_mapping",
                user_id=user_id,
                note_id=note_id,
                tag_id=tag_id
            )


    # --------------------------------------------------
    # 16. TASK LISTS
    # --------------------------------------------------

    task_list_data = [
        ("Personal", "Personal activities and goals", "#E6F463"),
        ("Work", "Office and professional tasks", "#60A5FA"),
        ("Learning", "Learning and practice tasks", "#A78BFA"),
        ("Projects", "Project development tasks", "#F59E0B"),
        ("Shopping", "Shopping and errands", "#F472B6")
    ]

    task_lists = {}

    for name, description, color in task_list_data:
        task_lists[name] = insert_row(
            "task_lists",
            user_id=user_id,
            name=name,
            description=description,
            color=color,
            position=len(task_lists),
            is_archived=False,
            is_deleted=False
        )


    # --------------------------------------------------
    # 17. TASK TAGS
    # --------------------------------------------------

    task_tag_data = [
        ("Urgent", "#EF4444"),
        ("Important", "#F59E0B"),
        ("Personal", "#E6F463"),
        ("Office", "#60A5FA"),
        ("Learning", "#A78BFA"),
        ("Project", "#22C55E"),
        ("Quick", "#38BDF8"),
        ("Follow-up", "#F472B6"),
        ("Planning", "#94A3B8"),
        ("Routine", "#14B8A6")
    ]

    task_tags = {}

    for name, color in task_tag_data:
        task_tags[name] = insert_row(
            "task_tags",
            user_id=user_id,
            name=name,
            color=color
        )


    # --------------------------------------------------
    # 18. TASKS AND CHECKLISTS
    # --------------------------------------------------

    task_examples = [
        ("Pay electricity bill", "Personal", "high"),
        ("Buy groceries", "Shopping", "medium"),
        ("Plan weekend trip", "Personal", "low"),
        ("Review monthly expenses", "Personal", "high"),
        ("Renew insurance", "Personal", "high"),
        ("Clean workspace", "Personal", "low"),
        ("Prepare project report", "Work", "high"),
        ("Attend team meeting", "Work", "medium"),
        ("Review pending emails", "Work", "medium"),
        ("Update documentation", "Work", "medium"),
        ("Complete Python practice", "Learning", "high"),
        ("Study Angular forms", "Learning", "medium"),
        ("Read SQLAlchemy documentation", "Learning", "low"),
        ("Practice API development", "Learning", "high"),
        ("Design dashboard layout", "Projects", "high"),
        ("Create authentication screen", "Projects", "medium"),
        ("Test login API", "Projects", "high"),
        ("Review database models", "Projects", "medium"),
        ("Implement expense filters", "Projects", "medium"),
        ("Plan task module", "Projects", "high"),
        ("Organize notes", "Personal", "low"),
        ("Book doctor appointment", "Personal", "medium"),
        ("Purchase household items", "Shopping", "medium"),
        ("Check subscription renewals", "Personal", "low"),
        ("Prepare weekly schedule", "Personal", "medium"),
        ("Review project progress", "Work", "high"),
        ("Complete pending assignments", "Learning", "high"),
        ("Update project README", "Projects", "low"),
        ("Backup important files", "Personal", "medium"),
        ("Plan next month's budget", "Personal", "high"),
        ("Review UI responsiveness", "Projects", "medium"),
        ("Test mobile layout", "Projects", "high"),
        ("Organize work folders", "Work", "low"),
        ("Prepare learning roadmap", "Learning", "medium"),
        ("Review completed tasks", "Personal", "low")
    ]

    task_ids = []

    for i, (title, list_name, priority) in enumerate(task_examples):
        status = random.choices(
            ["todo", "in_progress", "completed"],
            weights=[45, 25, 30]
        )[0]

        start_at = random_datetime(30)
        due_at = start_at + timedelta(days=random.randint(1, 20))
        completed_at = due_at if status == "completed" else None

        related_note_id = note_ids[i % len(note_ids)] if i % 3 == 0 else None
        related_transaction_id = transaction_ids[i % len(transaction_ids)] if i % 4 == 0 else None

        task_id = insert_row(
            "tasks",
            user_id=user_id,
            task_list_id=task_lists[list_name],
            parent_task_id=None,
            title=title,
            description=f"Demo task: {title}. Complete this activity and update its status.",
            status=status,
            priority=priority,
            start_at=start_at,
            due_at=due_at,
            reminder_at=due_at - timedelta(hours=2),
            is_reminder_done=status == "completed",
            completed_at=completed_at,
            position=i,
            is_flagged=i % 6 == 0,
            is_archived=False,
            is_deleted=False,
            related_note_id=related_note_id,
            related_transaction_id=related_transaction_id
        )

        task_ids.append(task_id)

        if i < 20:
            for j, content in enumerate(random.sample(checklist_examples, k=2)):
                insert_row(
                    "task_checklist_items",
                    user_id=user_id,
                    task_id=task_id,
                    content=content,
                    is_completed=random.choice([True, False]),
                    position=j
                )

        selected_tags = random.sample(list(task_tags.values()), k=2)

        for tag_id in selected_tags:
            insert_row(
                "task_tag_mapping",
                user_id=user_id,
                task_id=task_id,
                tag_id=tag_id
            )


    # --------------------------------------------------
    # 19. TASK RECURRENCES
    # --------------------------------------------------

    recurrence_data = [
        (0, "weekly"),
        (1, "daily"),
        (2, "monthly"),
        (3, "weekly"),
        (4, "monthly")
    ]

    for task_index, frequency in recurrence_data:
        start_date = today - timedelta(days=30)

        insert_row(
            "task_recurrences",
            user_id=user_id,
            task_id=task_ids[task_index],
            frequency=frequency,
            interval_value=1,
            start_date=start_date,
            end_date=None,
            next_due_date=today + timedelta(days=7),
            is_active=True
        )


    # --------------------------------------------------
    # 20. SUMMARY
    # --------------------------------------------------

    db.commit()

    print("\n========================================")
    print("       EXTANO DEMO DATA INSERTED")
    print("========================================")

    for name in [
        "accounts",
        "categories",
        "payment_methods",
        "transactions",
        "transfers",
        "budgets",
        "budget_categories",
        "recurring_transactions",
        "expense_tags",
        "expense_tag_mapping",
        "task_lists",
        "tasks",
        "task_checklist_items",
        "task_recurrences",
        "task_tags",
        "task_tag_mapping",
        "note_groups",
        "note_folders",
        "notes",
        "note_blocks",
        "note_list_items",
        "note_tags",
        "note_tag_mapping"
    ]:
        count = db.execute(
            select(func.count()).select_from(table(name)).where(
                table(name).c.user_id == user_id
            )
        ).scalar_one()

        print(f"{name:25} : {count}")

    print("========================================")
    print("Demo data successfully inserted!")
    print("You can now start building the dashboard.")
    print("========================================")


except SystemExit:
    db.rollback()

except Exception as error:
    db.rollback()
    print("\nERROR: Demo data insertion failed.")
    print(error)
    raise

finally:
    db.close()
    engine.dispose()

