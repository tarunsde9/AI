# Tool to calculate reimbursement

def calculate_reimbursement(
    expense_amount: float,
    max_amount: float
) -> dict:

    if expense_amount <= 0:
        return {
            "success": False,
            "error": "Expense amount must be greater than zero"
        }

    eligible_amount = min(expense_amount, max_amount)

    return {
        "success": True,
        "expense_amount": expense_amount,
        "max_amount": max_amount,
        "eligible_amount": eligible_amount,
        "rejected_amount": expense_amount - eligible_amount
    }
