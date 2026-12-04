from tools.policy_tool import check_policy


# Submit a reimbursement claim
def submit_claim(
    employee: str,
    category: str,
    amount: float
) -> dict:

    if amount <= 0:
        return {
            "success": False,
            "error": "Invalid claim amount"
        }

    # Always retrieve approval requirements from company policy
    policy_result = check_policy(category)

    if not policy_result["success"]:
        return policy_result

    policy = policy_result["policy"]

    # Check whether human approval is required
    if policy["approval_required"]:
        return {
            "success": False,
            "status": "pending_approval",
            "message": "Human approval is required"
        }

    return {
        "success": True,
        "status": "submitted",
        "employee": employee,
        "category": category,
        "amount": amount
    }


# Internal function called only after human confirmation
def approve_and_submit(
    employee: str,
    category: str,
    amount: float,
    human_confirmed: bool
) -> dict:

    if not human_confirmed:
        return {
            "success": False,
            "error": "Human approval not received"
        }

    policy_result = check_policy(category)

    if not policy_result["success"]:
        return policy_result

    if not policy_result["policy"]["approval_required"]:
        return {
            "success": False,
            "error": "This claim does not require approval"
        }

    return {
        "success": True,
        "status": "submitted",
        "employee": employee,
        "category": category,
        "amount": amount
    }
