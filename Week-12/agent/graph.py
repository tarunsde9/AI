
from langgraph.prebuilt import create_react_agent

from agent.agent import llm, tools
from agent.state import ExpenseState
from agent.storage import save_state, load_state
from agent.logger import log_tool_call

from tools.claim_tool import approve_and_submit


# Map registered tools by name
tool_map = {tool.name: tool for tool in tools}

# Create agent
agent = create_react_agent(
    model=llm,
    tools=tools,
    prompt=(
        "You are an employee reimbursement assistant. "
        "Check policies and calculate reimbursement amounts. "
        "Never submit claims requiring human approval automatically."
    )
)


def run_agent(
    user_message: str,
    employee: str,
    category: str,
    expense_amount: float,
    request_submission: bool = False
):

    # Create or restore task
    task = load_state()

    if task is None:
        task = ExpenseState(
            employee=employee,
            category=category,
            expense_amount=expense_amount
        )

    task.employee = employee
    task.category = category
    task.expense_amount = expense_amount
    task.approved = False
    task.status = "in_progress"

    save_state(task)

    # Run AI agent
    response = agent.invoke({
        "messages": [
            {"role": "user", "content": user_message}
        ]
    })

    # Use registered, logged tools
    policy_result = tool_map["check_policy"].invoke({
        "category": category
    })

    if not policy_result["success"]:
        task.status = "policy_not_found"
        save_state(task)
        return response["messages"][-1].content

    task.policy_checked = True

    policy = policy_result["policy"]
    task.approval_required = policy["approval_required"]

    calculation = tool_map["calculate_reimbursement"].invoke({
        "expense_amount": expense_amount,
        "max_amount": policy["max_amount"]
    })

    if not calculation["success"]:
        task.status = "calculation_failed"
        save_state(task)
        return calculation

    task.eligible_amount = calculation["eligible_amount"]

    # Handle submission
    if request_submission and task.approval_required:

        print("\nHuman approval required.")
        print(f"Eligible amount: ₹{task.eligible_amount}")

        confirmation = input("Approve claim? (yes/no): ").strip().lower()

        if confirmation == "yes":

            result = approve_and_submit(
                employee,
                category,
                task.eligible_amount,
                human_confirmed=True
            )

            log_tool_call(
                "approve_and_submit",
                {
                    "employee": employee,
                    "category": category,
                    "amount": task.eligible_amount
                },
                result
            )

            if result["success"]:
                task.approved = True
                task.status = "submitted"
            else:
                task.status = "submission_failed"

        else:
            task.status = "awaiting_approval"

    elif request_submission:

        result = tool_map["submit_claim"].invoke({
            "employee": employee,
            "category": category,
            "amount": task.eligible_amount
        })

        task.status = (
            "submitted" if result["success"]
            else "submission_failed"
        )

    else:
        task.status = (
            "awaiting_approval"
            if task.approval_required
            else "ready_for_submission"
        )

    # Save final state
    save_state(task)

    return response["messages"][-1].content
