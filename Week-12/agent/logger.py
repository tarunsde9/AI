import json
from datetime import datetime
from pathlib import Path


LOG_FILE = Path("data/tool_logs.json")


def log_tool_call(tool_name, arguments, result):

    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "tool": tool_name,
        "arguments": arguments,
        "result": result,
        "success": result.get("success", False)
    }

    # Append each log entry
    logs = []

    if LOG_FILE.exists():
        with open(LOG_FILE, "r") as file:
            logs = json.load(file)

    logs.append(log_entry)

    with open(LOG_FILE, "w") as file:
        json.dump(logs, file, indent=4)
