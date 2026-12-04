from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI

from tools.policy_tool import check_policy as policy_lookup
from tools.calculation_tool import calculate_reimbursement as calculate
from tools.claim_tool import submit_claim as submit

from agent.retry import execute_with_retry
from agent.logger import log_tool_call

import os
import dotenv

dotenv.load_dotenv()


# Common function to execute, retry and log tools
def run_tool(name, function, arguments):

    result = execute_with_retry(
        function,
        max_retries=3,
        **arguments
    )

    log_tool_call(name, arguments, result)

    return result


# Tool 1: Check reimbursement policy
@tool
def check_policy(category: str) -> dict:
    """Check company reimbursement policy for an expense category."""

    return run_tool(
        "check_policy",
        policy_lookup,
        {"category": category}
    )


# Tool 2: Calculate reimbursement
@tool
def calculate_reimbursement(
    expense_amount: float,
    max_amount: float
) -> dict:
    """Calculate eligible reimbursement amount."""

    return run_tool(
        "calculate_reimbursement",
        calculate,
        {
            "expense_amount": expense_amount,
            "max_amount": max_amount
        }
    )


# Tool 3: Submit reimbursement claim
@tool
def submit_claim(
    employee: str,
    category: str,
    amount: float
) -> dict:
    """Submit a claim only when company policy does not require approval."""

    return run_tool(
        "submit_claim",
        submit,
        {
            "employee": employee,
            "category": category,
            "amount": amount
        }
    )


# Initialize Gemini
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    api_key=os.getenv("GOOGLE_GENAI_API_KEY")
)

# Register tools
tools = [
    check_policy,
    calculate_reimbursement,
    submit_claim
]

# Bind tools to Gemini
llm_with_tools = llm.bind_tools(tools)