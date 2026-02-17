CATEGORY_KEYWORDS = {
    "Billing": ["invoice", "billing", "charge", "refund", "payment"],
    "Technical Issue": ["error", "crash", "timeout", "bug", "failed", "down"],
    "Account Access": ["login", "password", "mfa", "access denied", "locked"],
    "Feature Request": ["feature request", "please add", "enhancement", "would like"],
    "Data/Reporting": ["report", "data mismatch", "export", "dashboard"],
    "Integration/API": ["api", "webhook", "sdk", "rate limit", "401", "403"],
    "Security/Compliance": ["breach", "privacy", "unauthorized", "security"],
    "General Inquiry": ["how do i", "where can i", "question"],
}

ALLOWED_CATEGORIES = list(CATEGORY_KEYWORDS.keys())
ALLOWED_SEVERITIES = ["Low", "Medium", "High", "Critical"]
