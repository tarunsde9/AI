from agent.graph import run_agent

response = run_agent(
    user_message="I want to submit my travel reimbursement claim of 2500 rupees.",
    employee="John",
    category="travel",
    expense_amount=2500,
    request_submission=True
)

print("\nAgent Response:")
print(response)