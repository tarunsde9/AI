from pydantic import BaseModel
from typing import Optional


class ExpenseState(BaseModel):

    employee: str
    category: Optional[str] = None
    expense_amount: Optional[float] = None

    policy_checked: bool = False
    eligible_amount: Optional[float] = None

    approval_required: bool = False
    approved: bool = False

    status: str = "pending"
