REQUIRED_FIELDS_BY_CATEGORY = {
    "Technical Issue": [
        "account_id",
        "product_name",
        "environment",
        "error_message",
        "timestamp_of_issue",
        "steps_to_reproduce",
    ],
    "Account Access": [
        "account_id",
        "environment",
        "timestamp_of_issue",
    ],
    "Billing": [
        "account_id",
        "product_name",
        "timestamp_of_issue",
    ],
    "Integration/API": [
        "account_id",
        "product_name",
        "environment",
        "error_message",
        "steps_to_reproduce",
    ],
    "Security/Compliance": [
        "account_id",
        "environment",
        "error_message",
        "timestamp_of_issue",
        "affected_region",
    ],
}

DEFAULT_REQUIRED_FIELDS = [
    "account_id",
    "product_name",
]

FIELD_LABELS = {
    "customer_name": "customer name",
    "account_id": "account ID",
    "product_name": "product name",
    "environment": "environment",
    "error_message": "error message",
    "timestamp_of_issue": "timestamp of issue",
    "steps_to_reproduce": "steps to reproduce",
    "affected_region": "affected region",
    "attachments_referenced": "attachments",
}

ALLOWED_ENVIRONMENTS = {"prod", "staging", "dev"}
ALLOWED_REGIONS = {"na", "emea", "apac", "latam"}
