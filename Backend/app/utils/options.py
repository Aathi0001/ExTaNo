ACCOUNT_TYPES = [
    {"label": "Cash", "value": "cash", "icon": "wallet"},
    {"label": "Bank Account", "value": "bank", "icon": "landmark"},
    {"label": "Savings", "value": "savings", "icon": "piggy-bank"},
    {"label": "Wallet", "value": "wallet", "icon": "wallet"},
    {"label": "Credit Card", "value": "credit_card", "icon": "credit-card"},
    {"label": "Investment", "value": "investment", "icon": "chart-no-axes-combined"},
    {"label": "Other", "value": "other", "icon": "briefcase-business"},
]

CURRENCIES = [
    {"code": "INR", "name": "Indian Rupee", "symbol": "₹"},
    {"code": "USD", "name": "US Dollar", "symbol": "$"},
    {"code": "EUR", "name": "Euro", "symbol": "€"},
    {"code": "GBP", "name": "British Pound", "symbol": "£"},
    {"code": "JPY", "name": "Japanese Yen", "symbol": "¥"},
    {"code": "CAD", "name": "Canadian Dollar", "symbol": "CA$"},
    {"code": "AUD", "name": "Australian Dollar", "symbol": "A$"},
    {"code": "CHF", "name": "Swiss Franc", "symbol": "CHF"},
    {"code": "CNY", "name": "Chinese Yuan", "symbol": "¥"},
    {"code": "SGD", "name": "Singapore Dollar", "symbol": "S$"},
    {"code": "AED", "name": "UAE Dirham", "symbol": "د.إ"},
]

VALID_ACCOUNT_TYPES = {item["value"] for item in ACCOUNT_TYPES}
VALID_CURRENCIES = {item["code"] for item in CURRENCIES}