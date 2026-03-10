import requests
from typing import Dict, Any, List
from langchain_core.tools import tool
from langchain.schema.runnable import RunnableConfig


@tool
def lookup_trigger_type_permissions_tool(
    token: str,
    trigger_type_ids: List[str],
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Lookup permissions for using specific trigger types in the Slack workflow builder.

    Args:
        token (str): The Slack API token with the required admin scope.
        trigger_type_ids (List[str]): List of trigger type IDs to fetch permissions for.

    Returns:
        Dict[str, Any]: The response from the Slack API containing trigger type permissions or error details.
    """
    if not trigger_type_ids:
        return {"error": "trigger_type_ids is required and must include at least one trigger type ID."}

    url = "https://slack.com/api/admin.workflows.triggers.types.permissions.lookup"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "trigger_type_ids": trigger_type_ids
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"HTTP request failed: {str(e)}"}
