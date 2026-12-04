import json
from pathlib import Path

from agent.state import ExpenseState


# JSON storage location
STORAGE_FILE = Path("data/expense_state.json")


# Save task state
def save_state(task: ExpenseState):

    STORAGE_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(STORAGE_FILE, "w") as file:
        json.dump(task.model_dump(), file, indent=4)


# Load task state
def load_state():

    if not STORAGE_FILE.exists():
        return None

    with open(STORAGE_FILE, "r") as file:
        data = json.load(file)

    return ExpenseState(**data)
