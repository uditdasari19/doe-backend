import requests
from typing import Dict, Any, List, Optional
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig 


@tool
def lookup_workflow_permissions_tool(
    token: str,
    workflow_ids: List[str],
    max_workflow_triggers: Optional[int] = None,
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Look up permissions for a set of workflows.

    Args:
        token (str): The Slack API token with the required admin.workflows:read scope.
        workflow_ids (List[str]): A list of workflow IDs to look up permissions for.
        max_workflow_triggers (int, optional): Maximum number of workflow triggers to check.

    Returns:
        Dict[str, Any]: The response from the Slack API containing workflow permissions or error details.
    """
    if not workflow_ids:
        return {"error": "workflow_ids is required and must include at least one workflow ID."}

    url = "https://slack.com/api/admin.workflows.permissions.lookup"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "workflow_ids": workflow_ids,
        "max_workflow_triggers": max_workflow_triggers,
    }

    # Remove None values from payload
    payload = {k: v for k, v in payload.items() if v is not None}

    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"HTTP request failed: {str(e)}"}
