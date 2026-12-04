# Execute a tool with limited retries

def execute_with_retry(tool_function, max_retries=3, **kwargs):

    for attempt in range(max_retries):

        try:
            result = tool_function(**kwargs)

            if result.get("success"):
                return result

            # Don't retry invalid user input or business-rule errors
            return result

        except Exception as error:

            print(f"Attempt {attempt + 1} failed: {error}")

            if attempt == max_retries - 1:
                return {
                    "success": False,
                    "error": "Tool failed after maximum retries"
                }

# Simulate a tool that succeeds on its second attempt
attempts = 0

def temporary_tool():

    global attempts
    attempts += 1

    if attempts < 2:
        raise Exception("Temporary failure")

    return {"success": True, "message": "Operation completed"}


result = execute_with_retry(temporary_tool, max_retries=3)

print("\nRetry success result:")
print(result)