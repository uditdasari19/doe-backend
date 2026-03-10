import requests
from typing import Dict, Any, List
from langchain_core.tools import tool
from langchain_core.runnables.config import RunnableConfig


@tool
def lookup_function_permissions_tool(
    token: str,
    function_ids: List[str],
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Lookup permissions and visibility for multiple Slack functions.

    Args:
        token (str): The Slack API token with the required admin.workflows:read scope.
        function_ids (List[str]): A list of function IDs to fetch permissions for.

    Returns:
        Dict[str, Any]: The response from the Slack API containing function permissions or error details.
    """
    if not function_ids:
        return {"error": "function_ids is required and must include at least one function ID."}

    url = "https://slack.com/api/admin.functions.permissions.lookup"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "function_ids": function_ids
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"HTTP request failed: {str(e)}"}
