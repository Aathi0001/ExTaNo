
DEFAULT_CATEGORIES = [
    {"name": "Bills", "category_type": "expense"},
    {"name": "EMI", "category_type": "expense"},
    {"name": "Education", "category_type": "expense"},
    {"name": "Electronics", "category_type": "expense"},
    {"name": "Entertainment", "category_type": "expense"},
    {"name": "Food", "category_type": "expense"},
    {"name": "Groceries", "category_type": "expense"},
    {"name": "Health", "category_type": "expense"},
    {"name": "Household", "category_type": "expense"},
    {"name": "Housing", "category_type": "expense"},
    {"name": "Income", "category_type": "income"},
    {"name": "Investment", "category_type": "expense"},
    {"name": "Other", "category_type": "expense"},
    {"name": "Personal Care", "category_type": "expense"},
    {"name": "Shopping", "category_type": "expense"},
    {"name": "Subscriptions", "category_type": "expense"},
    {"name": "Transport", "category_type": "expense"},
    {"name": "Travel", "category_type": "expense"},
]



DEFAULT_PAYMENT_METHODS = [
    {"name": "Cash", "method_type": "cash"},
    {"name": "UPI", "method_type": "upi"},
    {"name": "Debit Card", "method_type": "card"},
    {"name": "Credit Card", "method_type": "card"},
    {"name": "Net Banking", "method_type": "online"},
    {"name": "Bank Transfer", "method_type": "bank_transfer"},
    {"name": "Wallet", "method_type": "wallet"},
    {"name": "Cheque", "method_type": "cheque"},
    {"name": "Other", "method_type": "other"},
]




DEFAULT_ACCOUNTS = [
    {
        "name": "Cash",
        "account_type": "cash",
        "initial_amount": 0.00,
        "currency": "INR",
        "is_active": True,
    }
]


DEFAULT_TASK_LISTS = [
    {
        "name": "My Tasks",
        "description": "My personal tasks",
        "color": "#4F46E5",
        "position": 0
    }
]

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


DEFAULT_COLOR_PALETTE = [
    {"name": "White", "hex_code": "#FFFFFF", "color_type": "general", "position": 1},
    {"name": "Yellow", "hex_code": "#FDE68A", "color_type": "general", "position": 2},
    {"name": "Green", "hex_code": "#BBF7D0", "color_type": "general", "position": 3},
    {"name": "Blue", "hex_code": "#BFDBFE", "color_type": "general", "position": 4},
    {"name": "Pink", "hex_code": "#FBCFE8", "color_type": "general", "position": 5},
    {"name": "Purple", "hex_code": "#DDD6FE", "color_type": "general", "position": 6},
    {"name": "Orange", "hex_code": "#FED7AA", "color_type": "general", "position": 7},
]
