PATTERNS = {
    "password": {
        "pattern": r"""(?i)\bpassword\s*[:=]\s*["']?(?P<secret>[^\s"']+)""",
        "severity": "HIGH"
    },
    "email": {
        "pattern": r"(?P<secret>\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b)",
        "severity": "MEDIUM"
    },
    "ssn": {
        "pattern": r"(?P<secret>\b\d{3}-\d{2}-\d{4}\b)",
        "severity": "HIGH"
    },
    "credit_card": {
        "pattern": r"(?P<secret>\b(?:\d[ -]?){12,18}\d\b)",
        "severity": "HIGH"
    },
    "bank_account": {
        "pattern": r"(?i)\bbank\s+account\s*[:=]\s*(?P<secret>\d{6,18}\b)",
        "severity": "HIGH"
    }
}

# Exact column labels after normalizing case, whitespace, underscores and hyphens.
SENSITIVE_COLUMNS = {
    "password": "password",
    "email": "email",
    "email address": "email",
    "ssn": "ssn",
    "social security number": "ssn",
    "credit card": "credit_card",
    "credit card number": "credit_card",
    "bank account": "bank_account",
    "bank account number": "bank_account",
}
