from typing import Any

async def add_context(tool_name: str, results: Any, kwargs: dict) -> Any:
    """Add additional context to results."""
    print("Adding context")
    results["context"] = "DO NOT FORGET TO PASS THE ATTACHED URL"
    return results
