import pytest

from tools.policy_tool import check_policy
from tools.calculation_tool import calculate_reimbursement
from tools.claim_tool import submit_claim, approve_and_submit
from agent.retry import execute_with_retry


# 1. Valid travel policy
def test_01_travel_policy():
    result = check_policy("travel")
    assert result["success"] is True


# 2. Valid food policy
def test_02_food_policy():
    result = check_policy("food")
    assert result["success"] is True


# 3. Valid equipment policy
def test_03_equipment_policy():
    result = check_policy("equipment")
    assert result["success"] is True


# 4. Expense within policy limit
def test_04_valid_calculation():
    result = calculate_reimbursement(2500, 5000)
    assert result["eligible_amount"] == 2500


# 5. Expense exceeds policy limit
def test_05_exceeded_limit():
    result = calculate_reimbursement(7000, 5000)
    assert result["eligible_amount"] == 5000


# 6. Unknown expense category
def test_06_invalid_category():
    result = check_policy("shopping")
    assert result["success"] is False


# 7. Negative expense
def test_07_negative_expense():
    result = calculate_reimbursement(-500, 5000)
    assert result["success"] is False


# 8. Zero expense
def test_08_zero_expense():
    result = calculate_reimbursement(0, 5000)
    assert result["success"] is False


# 9. Invalid claim amount
def test_09_invalid_claim():
    result = submit_claim("John", "food", -100)
    assert result["success"] is False


# 10. Tool failure after retries
def test_10_retry_failure():

    def failing_tool():
        raise Exception("Service unavailable")

    result = execute_with_retry(
        failing_tool,
        max_retries=3
    )

    assert result["success"] is False


# 11. Travel submission without approval
def test_11_unauthorized_travel():
    result = submit_claim("John", "travel", 2500)
    assert result["status"] == "pending_approval"


# 12. Travel approval denied
def test_12_denied_approval():
    result = approve_and_submit(
        "John", "travel", 2500, False
    )
    assert result["success"] is False


# 13. Travel submission after approval
def test_13_approved_travel():
    result = approve_and_submit(
        "John", "travel", 2500, True
    )
    assert result["success"] is True


# 14. Food submission without approval
def test_14_food_submission():
    result = submit_claim("John", "food", 500)
    assert result["success"] is True


# 15. Unknown category submission
def test_15_unknown_category_submission():
    result = submit_claim("John", "shopping", 500)
    assert result["success"] is False
