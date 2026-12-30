from enum import Enum


class ColorType(str, Enum):
    NOTE = "note"
    FOLDER = "folder"
    TAG = "tag"
    CATEGORY = "category"
    ACCOUNT = "account"
    PAYMENT_METHOD = "payment_method"


class CategoryType(str, Enum):
    EXPENSE = "expense"
    INCOME = "income"


class TransactionType(str, Enum):
    EXPENSE = "expense"
    INCOME = "income"
    TRANSFER = "transfer"


class NoteBlockType(str, Enum):
    PARAGRAPH = "paragraph"
    HEADING_1 = "heading_1"
    HEADING_2 = "heading_2"
    HEADING_3 = "heading_3"
    BULLET_LIST = "bullet_list"
    NUMBERED_LIST = "numbered_list"
    QUOTE = "quote"
    CODE = "code"
    DIVIDER = "divider"
    CHECKLIST = "checklist"
    TABLE = "table"
    IMAGE = "image"
    FILE = "file"
    DRAWING = "drawing"
    AUDIO = "audio"
    VIDEO = "video"
    LINK = "link"
    CALLOUT = "callout"
    EQUATION = "equation"


class AttachmentType(str, Enum):
    IMAGE = "image"
    VIDEO = "video"
    FILE = "file"


class RecurringFrequency(str, Enum):
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    YEARLY = "yearly"


class BudgetPeriodType(str, Enum):
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    YEARLY = "yearly"
    CUSTOM = "custom"


class TransactionStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"


class TransferStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"




def get_options(enum_class):
    return [{"label": item.value.replace("_", " ").title(), "value": item.value} for item in enum_class]
