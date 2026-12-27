"""
ExTaNo sample seed data
Run from the Backend directory:
    python seed_data.py

This script uses the SQLAlchemy models in app.models and the project's SessionLocal.
It creates one demo user (id=1 if available), all 64 shared palette colors,
sample Notes data, and a broad Expense dataset.

IMPORTANT:
- Run against a development database, not a database containing real data.
- The script is designed to run once. It checks for the seed marker folder before
  inserting the sample Notes/Expense records.
- Attachment paths point to Backend/attachment/<filename>. The files are not copied.
"""

import json
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

from sqlalchemy import select

from app.databases.connection import SessionLocal, engine
from app.databases.base import Base


from app.models.core import User, ColorPalette
from app.models.expense import Account, Category, PaymentMethod, Budget, BudgetCategory, RecurringTransaction, Transaction, Transfer, ExpenseTag, ExpenseTagMapping
from app.models.notes import NoteFolder, Note, NoteBlock, NoteAttachment, NoteListItem, NoteTag, NoteTagMapping, NoteReminder


Base.metadata.create_all(bind=engine)

UTC = timezone.utc
NOW = datetime.now(UTC)
TODAY = NOW.date()
USER_ID = 1
ATTACHMENT_DIR = Path(__file__).resolve().parent / "attachment"

USER_DATA = {
    "id": 1,
    "username": "aathi_sg",
    "email": "p.aathisivaganesh@gmail.com",
    "password_hash": "$argon2id$v=19$m=65536,t=3,p=4$yoW/ntSfOArS0O2HYa6HwQ$hFfgY4tdPtUpNsCZesXtmqrDWLz9Z6tEj0HXr6oqaik",
    "full_name": "Aathi Siva Ganesh",
    "is_active": True,
    "is_verified": False,
}

# The palette entries below reproduce the supplied 64-color palette.
PALETTE = [
    ("Dark Grey", "#3A3A3A", "note"), ("White", "#FFFFFF", "note"),
    ("Lavender", "#B39DDB", "note"), ("Sky Blue", "#81D4FA", "note"),
    ("Mint", "#80CBC4", "note"), ("Sage", "#A5C9A5", "note"),
    ("Peach", "#FFCCBC", "note"), ("Rose", "#F48FB1", "note"),
    ("Butter", "#FFF59D", "note"), ("Slate", "#90A4AE", "note"),
    ("Blue", "#64B5F6", "folder"), ("Purple", "#9575CD", "folder"),
    ("Green", "#81C784", "folder"), ("Orange", "#FFB74D", "folder"),
    ("Pink", "#F06292", "folder"), ("Grey", "#90A4AE", "folder"),
    ("Teal", "#4DB6AC", "folder"), ("Red", "#E57373", "folder"),
    ("Indigo", "#7986CB", "folder"), ("Lime", "#AED581", "folder"),
    ("Red", "#EF5350", "tag"), ("Orange", "#FFA726", "tag"),
    ("Yellow", "#FDD835", "tag"), ("Green", "#66BB6A", "tag"),
    ("Teal", "#26A69A", "tag"), ("Blue", "#42A5F5", "tag"),
    ("Purple", "#AB47BC", "tag"), ("Pink", "#EC407A", "tag"),
    ("Indigo", "#5C6BC0", "tag"), ("Lime", "#9CCC65", "tag"),
    ("Brown", "#8D6E63", "tag"), ("Grey", "#78909C", "tag"),
    ("Crimson", "#E53935", "category"), ("Coral", "#FF7043", "category"),
    ("Amber", "#FFB300", "category"), ("Forest Green", "#43A047", "category"),
    ("Emerald", "#00A884", "category"), ("Ocean Blue", "#1E88E5", "category"),
    ("Royal Blue", "#3949AB", "category"), ("Violet", "#8E24AA", "category"),
    ("Magenta", "#D81B60", "category"), ("Turquoise", "#00ACC1", "category"),
    ("Olive", "#827717", "category"), ("Brown", "#795548", "category"),
    ("Emerald", "#2EAD72", "account"), ("Blue", "#3985D6", "account"),
    ("Violet", "#8967CE", "account"), ("Amber", "#D99A32", "account"),
    ("Rose", "#D66A83", "account"), ("Slate", "#718096", "account"),
    ("Teal", "#269C9C", "account"), ("Coral", "#E47759", "account"),
    ("Indigo", "#5967B1", "account"), ("Olive", "#8B9950", "account"),
    ("Blue", "#4285D4", "payment_method"), ("Green", "#34A853", "payment_method"),
    ("Purple", "#9575CD", "payment_method"), ("Orange", "#F2994A", "payment_method"),
    ("Teal", "#26A69A", "payment_method"), ("Grey", "#78909C", "payment_method"),
    ("Red", "#E57373", "payment_method"), ("Pink", "#EC407A", "payment_method"),
    ("Indigo", "#5C6BC0", "payment_method"), ("Cyan", "#26C6DA", "payment_method"),
]

# Actual files listed in Backend/attachment. Sizes are bytes from the directory listing.
ATTACHMENTS = [
    ("00eee22767b0729f5e4627f2a808ec74.jpg", "image", "image/jpeg", 196314),
    ("0539179a75d8d50e5d3a402c2c97982e.gif", "image", "image/gif", 48506),
    ("0b0d303233bbb163e6cfeebb025b9284.jpg", "image", "image/jpeg", 145481),
    ("0caec8ce4267e074f9ad9d2acdc47603.gif", "image", "image/gif", 87531),
    ("136386e3626422ede75931a310490122.jpg", "image", "image/jpeg", 219614),
    ("1cf3eca2f064d11ccb11604b7938c372.jpg", "image", "image/jpeg", 74616),
    ("1f43b524bb26f6d239202efa4d37a123.jpg", "image", "image/jpeg", 50863),
    ("1f929b53103d7b144eb615cf41c0f083.jpg", "image", "image/jpeg", 227082),
    ("1ffd3ced7213f1fdb9744efae96bb31d.jpg", "image", "image/jpeg", 16608),
    ("5de0b3ae509c6693464a7ff361d1e005.jpg", "image", "image/jpeg", 131844),
    ("7e52c4faa8970608c990d0a38c0595ae.jpg", "image", "image/jpeg", 164643),
    ("8b3215c7ee7dbd5e33b36383a83a04b7.gif", "image", "image/gif", 133680),
    ("d30938536d54a42d54a12a0b1c8fa67e.jpg", "image", "image/jpeg", 156251),
    ("dbca60fa4f23fbbe7420e8668b8883b3.jpg", "image", "image/jpeg", 101807),
    ("e4fbc9e32a2fd4c98d1c366996377369.jpg", "image", "image/jpeg", 90633),
    ("IMG-20261012-WA0021.jpg", "image", "image/jpeg", 120199),
    ("IMG_20260416_222606_159.jpg", "image", "image/jpeg", 441630),
    ("IMG_20261007_080150_905.jpg", "image", "image/jpeg", 111089),
    ("IMG_20261106_085926_872.jpg", "image", "image/jpeg", 77325),
    ("images (20).mp4", "video", "video/mp4", 2103418),
    ("YouCut_20220108_204106990.mp4", "video", "video/mp4", 822023),
]

def dt(days_ago=0, hour=9):
    return (NOW - timedelta(days=days_ago)).replace(hour=hour, minute=0, second=0, microsecond=0)

def money(value):
    return Decimal(str(value)).quantize(Decimal("0.01"))

def add_block(db, note_id, block_type, content=None, position=0):
    block = NoteBlock(note_id=note_id, block_type=block_type, content=content, position=position)
    db.add(block)
    db.flush()
    return block

def ensure_user(db):
    user = db.get(User, USER_ID)
    if user:
        # Preserve the existing account and its credentials exactly.
        return user
    user = User(**USER_DATA, created_at=NOW, updated_at=NOW)
    db.add(user)
    db.flush()
    return user

def seed_palette(db):
    existing = {(c.name, c.color_type): c for c in db.scalars(select(ColorPalette)).all()}
    for position, (name, hex_code, color_type) in enumerate(PALETTE):
        key = (name, color_type)
        if key not in existing:
            color = ColorPalette(name=name, hex_code=hex_code, color_type=color_type,
                                 position=sum(1 for x in PALETTE[:position] if x[2] == color_type),
                                 is_active=True, created_at=NOW)
            db.add(color)
            db.flush()
            existing[key] = color
        elif existing[key].hex_code != hex_code:
            # Keep an already-existing palette row; don't silently overwrite user data.
            pass
    return existing

def seed_notes(db, colors):
    marker = db.scalar(select(NoteFolder).where(NoteFolder.user_id == USER_ID, NoteFolder.name == "Seed - Personal"))
    if marker:
        print("Notes seed marker already exists; skipping Notes inserts.")
        return

    folder_specs = [
        ("Seed - Personal", None, "Blue", True, False),
        ("Learning", 0, "Purple", True, False),
        ("Programming", 1, "Green", False, False),
        ("Reading", 1, "Orange", False, False),
        ("Work", None, "Pink", False, False),
        ("Projects", 4, "Grey", False, False),
        ("Finance", None, "Teal", False, False),
        ("Travel", None, "Red", False, False),
        ("Health & Routine", None, "Indigo", False, False),
        ("Archived Ideas", None, "Lime", False, True),
    ]
    folders = []
    for name, parent_index, color_name, pinned, archived in folder_specs:
        folder = NoteFolder(user_id=USER_ID, parent_id=None, name=name,
            description=f"Sample folder: {name}", color_id=colors[(color_name, "folder")].id,
            position=len(folders), is_pinned=pinned, is_archived=archived,
            is_deleted=False, created_at=dt(100), updated_at=NOW)
        db.add(folder)
        db.flush()
        folders.append(folder)
    for index, spec in enumerate(folder_specs):
        parent_index = spec[1]
        if parent_index is not None:
            folders[index].parent_id = folders[parent_index].id

    note_specs = [
        ("Python Learning Roadmap", 1, "Lavender", True, False, False, False),
        ("FastAPI Notes", 2, "Sky Blue", False, True, False, False),
        ("SQLAlchemy Relationships", 2, "Mint", False, False, True, False),
        ("Angular Study Notes", 1, "Sage", False, False, False, False),
        ("Books to Read", 3, "Peach", False, False, False, False),
        ("Daily Journal - Monday", 0, "Rose", True, False, False, False),
        ("Daily Journal - Tuesday", 0, "Butter", False, False, False, False),
        ("Meeting Notes - Product", 5, "Slate", False, False, False, False),
        ("Project ExTaNo Ideas", 5, "Dark Grey", True, False, True, False),
        ("Monthly Expense Review", 6, "White", False, False, False, False),
        ("Trip Checklist", 7, "Lavender", False, False, False, False),
        ("Morning Routine", 8, "Sky Blue", False, False, False, False),
        ("Archived UI Concepts", 9, "Mint", False, False, False, True),
        ("Quick Recipe Collection", 0, "Sage", False, False, False, False),
        ("Useful Websites", 1, "Peach", False, False, False, False),
        ("Work Follow-ups", 4, "Rose", False, False, False, False),
        ("Database Design", 2, "Butter", True, False, False, False),
        ("Cloud Deployment Notes", 5, "Slate", False, False, False, False),
        ("Personal Goals", 0, "Dark Grey", False, False, False, False),
        ("Learning Resources", 3, "White", False, False, False, False),
    ]
    notes = []
    for i, (title, folder_index, color_name, pinned, locked, favorite, archived) in enumerate(note_specs):
        note = Note(user_id=USER_ID, folder_id=folders[folder_index].id, title=title,
            color_id=colors[(color_name, "note")].id, position=i, is_pinned=pinned,
            is_locked=locked, is_favorite=favorite, is_archived=archived,
            is_deleted=False, created_at=dt(60-i), updated_at=dt(i))
        db.add(note)
        db.flush()
        notes.append(note)

    # Include every requested block type. JSON-backed types are serialized strings.
    block_examples = [
        ("paragraph", "This is a sample paragraph block with editable plain text."),
        ("heading_1", "Main heading example"),
        ("heading_2", "Section heading example"),
        ("heading_3", "Small heading example"),
        ("bullet_list", json.dumps(["First bullet", "Second bullet", "Third bullet"], ensure_ascii=False)),
        ("numbered_list", json.dumps(["First step", "Second step", "Third step"], ensure_ascii=False)),
        ("quote", "Small progress every day adds up."),
        ("code", "def greet(name):\n    return f'Hello, {name}'"),
        ("divider", None),
        ("checklist", None),
        ("table", json.dumps({"columns": ["Task", "Status", "Priority"], "rows": [["Design", "Done", "High"], ["Testing", "Pending", "Medium"]]}, ensure_ascii=False)),
        ("drawing", json.dumps({"version": 1, "strokes": [{"color": "#E6F463", "width": 3, "points": [[10, 10], [30, 25], [55, 12]]}]}, ensure_ascii=False)),
        ("link", json.dumps({"url": "https://fastapi.tiangolo.com/", "title": "FastAPI Documentation"}, ensure_ascii=False)),
        ("callout", json.dumps({"style": "info", "title": "Remember", "text": "Review this topic again next week."}, ensure_ascii=False)),
        ("equation", r"\frac{a^2+b^2}{c^2}=1"),
    ]
    for index, (block_type, content) in enumerate(block_examples):
        add_block(db, notes[index % len(notes)].id, block_type, content, index)

    # Dedicated checklist block with list items stored separately.
    checklist = add_block(db, notes[0].id, "checklist", None, 20)
    checklist_items = [
        ("Review Python basics", True), ("Practice SQL joins", True),
        ("Build a FastAPI endpoint", False), ("Write unit tests", False),
        ("Review Angular services", False), ("Check deployment logs", True),
        ("Update project README", False), ("Test mobile layout", False),
        ("Review database indexes", True), ("Prepare weekly summary", False),
        ("Organize learning resources", True), ("Back up project files", False),
    ]
    for pos, (content, completed) in enumerate(checklist_items):
        db.add(NoteListItem(block_id=checklist.id, content=content, is_completed=completed,
                            position=pos, created_at=dt(12), updated_at=NOW))

    # Attach every supplied media file to a matching image/video block.
    attachment_note = notes[8]
    media_blocks = []
    for i, (filename, file_type, mime_type, file_size) in enumerate(ATTACHMENTS):
        block_type = "video" if file_type == "video" else ("file" if i in (2, 9) else "image")
        block = add_block(db, attachment_note.id, block_type, None, 30 + i)
        media_blocks.append(block)
        attachment_type = "file" if block_type == "file" else file_type
        db.add(NoteAttachment(block_id=block.id, file_name=filename,
            file_path=f"attachment/{filename}", file_type=attachment_type,
            mime_type=mime_type, file_size=file_size, created_at=dt(20-i)))
    # Audio block is represented as a block without a media attachment because no audio file was supplied.
    add_block(db, notes[14].id, "audio", None, 50)

    tag_names = [
        "Important", "Ideas", "Learning", "Work", "Personal", "Review",
        "Urgent", "Reference", "Planning", "Completed", "In Progress", "Later",
    ]
    tag_colors = ["Red", "Orange", "Yellow", "Green", "Teal", "Blue",
                  "Purple", "Pink", "Indigo", "Lime", "Brown", "Grey"]
    tags = []
    for name, color_name in zip(tag_names, tag_colors):
        tag = NoteTag(user_id=USER_ID, name=name, color_id=colors[(color_name, "tag")].id, created_at=NOW)
        db.add(tag)
        db.flush()
        tags.append(tag)
    for note_index, note in enumerate(notes):
        for offset in range(2):
            tag = tags[(note_index + offset * 3) % len(tags)]
            db.add(NoteTagMapping(note_id=note.id, tag_id=tag.id))

    reminder_specs = [
        (0, 1, True, "FREQ=DAILY"), (1, 2, True, None), (2, 3, False, None),
        (3, 5, True, "FREQ=WEEKLY"), (4, 7, True, None), (5, 0, False, None),
        (6, 10, True, "FREQ=DAILY"), (7, 12, True, None), (8, 14, True, None),
        (9, 18, False, None), (10, 20, True, "FREQ=MONTHLY"),
        (11, 25, True, None), (12, 30, False, None), (13, 35, True, None),
        (14, 40, True, "FREQ=WEEKLY"),
    ]
    for note_index, days, enabled, repeat in reminder_specs:
        db.add(NoteReminder(note_id=notes[note_index].id, remind_at=dt(-days, 9),
            is_enabled=enabled, notified_at=dt(days, 9) if not enabled else None,
            repeat_rule=repeat, created_at=dt(15), updated_at=NOW))

    # A soft-deleted note and folder exercise trash-state rendering.
    deleted_folder = NoteFolder(user_id=USER_ID, name="Seed - Deleted Folder",
        description="Sample soft-deleted folder", color_id=colors[("Red", "folder")].id,
        position=99, is_pinned=False, is_archived=False, is_deleted=True,
        deleted_at=dt(2), created_at=dt(40), updated_at=NOW)
    db.add(deleted_folder)
    db.flush()
    deleted_note = Note(user_id=USER_ID, folder_id=deleted_folder.id, title="Deleted Sample Note",
        color_id=colors[("Rose", "note")].id, position=99, is_pinned=False,
        is_locked=False, is_favorite=False, is_archived=False, is_deleted=True,
        deleted_at=dt(1), created_at=dt(20), updated_at=NOW)
    db.add(deleted_note)

def seed_expenses(db, colors):
    marker = db.scalar(select(Account).where(Account.user_id == USER_ID, Account.name == "Seed Cash Wallet"))
    if marker:
        print("Expense seed marker already exists; skipping Expense inserts.")
        return

    account_specs = [
        ("Seed Cash Wallet", "cash", 2500, "Emerald", "wallet"),
        ("Main Bank Account", "bank", 45000, "Blue", "landmark"),
        ("Savings Account", "bank", 85000, "Violet", "piggy-bank"),
        ("UPI Wallet", "wallet", 3200, "Amber", "wallet"),
        ("Emergency Fund", "savings", 25000, "Rose", "shield-check"),
        ("Travel Account", "bank", 12000, "Slate", "plane"),
        ("Investment Account", "investment", 50000, "Teal", "chart-no-axes-combined"),
        ("Gift Card Balance", "wallet", 1500, "Coral", "gift"),
        ("Old Cash Account", "cash", 500, "Indigo", "wallet"),
        ("Secondary Bank", "bank", 18000, "Olive", "landmark"),
    ]
    accounts = []
    for name, kind, initial, color_name, icon in account_specs:
        account = Account(user_id=USER_ID, name=name, account_type=kind, initial_amount=money(initial), currency="INR", color_id=colors[(color_name, "account")].id, icon=icon, description=f"Sample {kind} account", is_active=name != "Old Cash Account", created_at=dt(120), updated_at=NOW, deactivated_at=dt(5) if name == "Old Cash Account" else None)
        db.add(account)
        db.flush()
        accounts.append(account)

    category_specs = [
        ("Food", "expense", "utensils", "Crimson", None),
        ("Groceries", "expense", "shopping-basket", "Coral", 0),
        ("Restaurants", "expense", "coffee", "Amber", 0),
        ("Transport", "expense", "car", "Forest Green", None),
        ("Fuel", "expense", "fuel", "Emerald", 3),
        ("Utilities", "expense", "zap", "Ocean Blue", None),
        ("Internet", "expense", "wifi", "Royal Blue", 5),
        ("Shopping", "expense", "shopping-bag", "Violet", None),
        ("Health", "expense", "heart-pulse", "Magenta", None),
        ("Entertainment", "expense", "clapperboard", "Turquoise", None),
        ("Education", "expense", "book-open", "Olive", None),
        ("Salary", "income", "wallet", "Brown", None),
        ("Freelance", "income", "laptop", "Crimson", None),
        ("Interest", "income", "trending-up", "Coral", None),
    ]
    categories = []
    for name, kind, icon, color_name, parent_index in category_specs:
        category = Category(user_id=USER_ID, name=name, category_type=kind, icon=icon,
            color_id=colors[(color_name, "category")].id,
            parent_id=categories[parent_index].id if parent_index is not None else None,
            description=f"Sample {kind} category: {name}", is_active=True,
            created_at=dt(100), updated_at=NOW)
        db.add(category)
        db.flush()
        categories.append(category)

    method_specs = [
        ("UPI - GPay", "upi", "Blue", 1, "smartphone"),
        ("UPI - PhonePe", "upi", "Green", 1, "smartphone"),
        ("Cash", "cash", "Purple", 0, "banknote"),
        ("Debit Card", "card", "Orange", 1, "credit-card"),
        ("Credit Card", "card", "Teal", 1, "credit-card"),
        ("Net Banking", "bank_transfer", "Grey", 1, "landmark"),
        ("NEFT", "bank_transfer", "Red", 1, "arrow-left-right"),
        ("IMPS", "bank_transfer", "Pink", 1, "arrow-left-right"),
        ("Wallet", "wallet", "Indigo", 3, "wallet"),
        ("Cheque", "cheque", "Cyan", 9, "file-text"),
    ]
    methods = []
    for name, kind, color_name, account_index, icon in method_specs:
        method = PaymentMethod(user_id=USER_ID, name=name, method_type=kind, color_id=colors[(color_name, "payment_method")].id, account_id=accounts[account_index].id, icon=icon, description=f"Sample payment method: {name}", is_active=name != "Cheque", created_at=dt(90), updated_at=NOW)
        db.add(method)
        db.flush()
        methods.append(method)

    budget_specs = [
        ("Monthly Essentials", 22000, 0, 30, True),
        ("Food & Dining", 8000, 0, 30, True),
        ("Transport Plan", 5000, 0, 30, True),
        ("Learning Budget", 6000, 0, 30, True),
        ("Travel Savings Plan", 15000, 30, 120, True),
        ("Health & Wellness", 4000, 0, 30, True),
        ("Shopping Limit", 7000, 0, 30, True),
        ("Previous Month Budget", 18000, 60, 30, False),
        ("Annual Subscriptions", 12000, 0, 365, True),
        ("Emergency Spending", 10000, 0, 30, True),
    ]
    budgets = []
    for name, amount, start_ago, duration, active in budget_specs:
        start = TODAY - timedelta(days=start_ago)
        end = start + timedelta(days=duration)
        budget = Budget(user_id=USER_ID, name=name, amount=money(amount),
            period_type="monthly" if duration <= 30 else ("yearly" if duration >= 365 else "custom"),
            start_date=start, end_date=end, description=f"Sample budget: {name}",
            is_active=active, created_at=dt(80), updated_at=NOW)
        db.add(budget)
        db.flush()
        budgets.append(budget)
    allocations = [
        (0, 1, 5000), (0, 3, 3500), (0, 5, 4000), (0, 7, 5000), (0, 8, 2500),
        (1, 1, 4500), (1, 2, 3500), (2, 3, 3000), (2, 4, 2000),
        (3, 10, 6000), (4, 3, 5000), (4, 7, 10000), (5, 8, 4000),
        (6, 7, 7000), (7, 1, 6000), (7, 5, 5000), (8, 5, 6000),
        (8, 9, 6000), (9, 8, 5000), (9, 3, 5000),
    ]
    for budget_index, category_index, amount in allocations:
        db.add(BudgetCategory(budget_id=budgets[budget_index].id,
            category_id=categories[category_index].id, allocated_amount=money(amount), created_at=NOW))

    recurring_specs = [
        ("Monthly Internet Bill", "expense", 999, 6, 1, 0, "monthly"),
        ("House Rent", "expense", 9000, 5, 1, 3, "monthly"),
        ("Salary Credit", "income", 35000, 11, 1, 5, "monthly"),
        ("Music Subscription", "expense", 149, 9, 1, 0, "monthly"),
        ("Cloud Storage", "expense", 130, 9, 1, 0, "monthly"),
        ("Gym Membership", "expense", 1200, 8, 0, 2, "monthly"),
        ("Weekly Groceries", "expense", 1200, 1, 0, 0, "weekly"),
        ("Freelance Retainer", "income", 5000, 12, 1, 1, "monthly"),
        ("Annual Domain Renewal", "expense", 899, 9, 1, 1, "yearly"),
        ("Quarterly Insurance", "expense", 4500, 8, 1, 5, "quarterly"),
        ("Monthly Investment", "expense", 3000, 0, 1, 5, "monthly"),
        ("Online Course", "expense", 799, 10, 1, 0, "monthly"),
        ("Water Bill", "expense", 350, 5, 1, 0, "monthly"),
        ("Mobile Recharge", "expense", 299, 5, 1, 0, "monthly"),
        ("Inactive Magazine", "expense", 199, 9, 0, 0, "monthly"),
    ]
    recurring = []
    for i, (title, kind, amount, category_index, account_index, method_index, frequency) in enumerate(recurring_specs):
        start = TODAY - timedelta(days=180 + i * 3)
        active = i != 14
        item = RecurringTransaction(user_id=USER_ID, title=title, transaction_type=kind,
            amount=money(amount), category_id=categories[category_index].id,
            account_id=accounts[account_index].id, payment_method_id=methods[method_index].id,
            frequency=frequency, start_date=start, end_date=None,
            next_due_date=TODAY + timedelta(days=(i % 20) + 1),
            last_generated_date=TODAY - timedelta(days=(i % 12) + 1),
            description=f"Sample recurring item: {title}", is_active=active,
            created_at=dt(150), updated_at=NOW)
        db.add(item)
        db.flush()
        recurring.append(item)

    # 30 transactions, including income, expenses, varied dates, methods, accounts,
    # statuses, recurring links, and large/small amounts.
    transaction_templates = [
        ("Weekly Groceries", "expense", 850, 1, 0, 2, None, "completed"),
        ("Monthly Salary", "income", 35000, 11, 1, 5, 2, "completed"),
        ("Internet Bill", "expense", 999, 6, 1, 0, 0, "completed"),
        ("Tea and Snacks", "expense", 85, 2, 0, 2, None, "completed"),
        ("Petrol Refill", "expense", 1500, 4, 1, 3, None, "completed"),
        ("Freelance Payment", "income", 7500, 12, 1, 5, 7, "completed"),
        ("Online Course Fee", "expense", 2499, 10, 1, 0, 11, "completed"),
        ("Doctor Consultation", "expense", 700, 8, 0, 2, None, "completed"),
        ("Movie Tickets", "expense", 480, 9, 3, 8, None, "completed"),
        ("Electricity Bill", "expense", 1850, 5, 1, 5, None, "completed"),
        ("Restaurant Dinner", "expense", 1250, 2, 3, 0, None, "completed"),
        ("Book Purchase", "expense", 650, 10, 0, 2, None, "completed"),
        ("Cab Ride", "expense", 320, 3, 3, 0, None, "completed"),
        ("Water Bill", "expense", 350, 5, 1, 5, 12, "completed"),
        ("Mobile Recharge", "expense", 299, 5, 3, 8, 13, "completed"),
        ("Interest Credit", "income", 425, 13, 2, 5, None, "completed"),
        ("New Headphones", "expense", 3499, 7, 1, 3, None, "pending"),
        ("Grocery Supermarket", "expense", 2130, 1, 3, 0, None, "completed"),
        ("Monthly Rent", "expense", 9000, 5, 1, 5, 1, "completed"),
        ("Gym Membership", "expense", 1200, 8, 1, 3, 5, "completed"),
        ("UPI Transfer Fee", "expense", 12, 3, 3, 0, None, "failed"),
        ("Laptop Repair", "expense", 4200, 7, 1, 3, None, "completed"),
        ("Cash Withdrawal", "expense", 2000, 3, 1, 5, None, "completed"),
        ("Client Refund", "income", 1800, 12, 1, 5, None, "completed"),
        ("Annual Domain", "expense", 899, 9, 1, 5, 8, "completed"),
        ("Insurance Premium", "expense", 4500, 8, 1, 5, 9, "pending"),
        ("Vegetables", "expense", 260, 0, 0, 2, None, "completed"),
        ("Emergency Medical", "expense", 6800, 8, 1, 3, None, "completed"),
        ("Project Bonus", "income", 12000, 11, 1, 5, None, "completed"),
        ("Weekend Shopping", "expense", 2750, 7, 3, 0, None, "completed"),
    ]
    transactions = []
    for i, (title, kind, amount, category_index, account_index, method_index, recurring_index, status) in enumerate(transaction_templates):
        transaction = Transaction(user_id=USER_ID, title=title, transaction_type=kind,
            amount=money(amount), account_id=accounts[account_index].id,
            category_id=categories[category_index].id, payment_method_id=methods[method_index].id,
            recurring_transaction_id=recurring[recurring_index].id if recurring_index is not None else None,
            transaction_date=dt(i * 2, 10 + (i % 8)), description=f"Sample {kind} transaction: {title}",
            reference_number=f"EXT-TXN-{i+1:04d}", status=status,
            created_at=dt(i * 2), updated_at=NOW)
        db.add(transaction)
        db.flush()
        transactions.append(transaction)

    # 20 transfers with varied source/destination combinations and states.
    for i in range(20):
        from_index = i % len(accounts)
        to_index = (i * 3 + 1) % len(accounts)
        if to_index == from_index:
            to_index = (to_index + 1) % len(accounts)
        transfer = Transfer(user_id=USER_ID, from_account_id=accounts[from_index].id,
            to_account_id=accounts[to_index].id, amount=money([250, 500, 750, 1000, 1500, 2500, 5000][i % 7]),
            transfer_date=dt(i * 3, 14), description=f"Sample account transfer {i+1}",
            reference_number=f"EXT-TRF-{i+1:04d}",
            status="pending" if i in (5, 14) else ("failed" if i == 18 else "completed"),
            created_at=dt(i * 3), updated_at=NOW)
        db.add(transfer)

    expense_tag_names = ["Essential", "Optional", "Recurring", "One-time", "Online", "Cash",
        "Family", "Work", "Travel", "Health", "Tax", "Review"]
    expense_tag_colors = ["Red", "Orange", "Yellow", "Green", "Teal", "Blue",
        "Purple", "Pink", "Indigo", "Lime", "Brown", "Grey"]
    expense_tags = []
    for name, color_name in zip(expense_tag_names, expense_tag_colors):
        tag = ExpenseTag(user_id=USER_ID, name=name,
            color_id=colors[(color_name, "tag")].id, created_at=NOW)
        db.add(tag)
        db.flush()
        expense_tags.append(tag)
    for i, transaction in enumerate(transactions):
        for offset in range(2):
            tag = expense_tags[(i + offset * 5) % len(expense_tags)]
            db.add(ExpenseTagMapping(transaction_id=transaction.id, tag_id=tag.id))

def main():
    db = SessionLocal()
    try:
        ensure_user(db)
        colors = seed_palette(db)
        db.flush()
        seed_notes(db, colors)
        seed_expenses(db, colors)
        db.commit()
        print("ExTaNo sample seed data inserted successfully.")
        print(f"Attachment directory: {ATTACHMENT_DIR}")
        missing = [name for name, _, _, _ in ATTACHMENTS if not (ATTACHMENT_DIR / name).is_file()]
        if missing:
            print("WARNING: These referenced attachment files were not found:")
            for name in missing:
                print(f"  - {name}")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    main()
