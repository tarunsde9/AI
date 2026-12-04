# Company reimbursement policies

POLICIES = {
    "travel": {
        "max_amount": 5000,
        "receipt_required": True,
        "approval_required": True
    },
    "food": {
        "max_amount": 1000,
        "receipt_required": True,
        "approval_required": False
    },
    "equipment": {
        "max_amount": 10000,
        "receipt_required": True,
        "approval_required": True
    }
}


# Tool to check reimbursement policy
def check_policy(category: str) -> dict:

    category = category.lower().strip()

    if category not in POLICIES:
        return {
            "success": False,
            "error": f"No policy found for {category}"
        }

    return {
        "success": True,
        "category": category,
        "policy": POLICIES[category]
    }
