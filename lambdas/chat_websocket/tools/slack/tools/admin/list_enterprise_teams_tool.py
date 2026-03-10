import requests
from typing import Dict, Any, Optional
from langchain_core.tools import tool
from langchain.schema.runnable import RunnableConfig


@tool
def list_enterprise_teams_tool(
    token: str,
    cursor: Optional[str] = None,
    limit: Optional[int] = None,
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Fetch all teams (workspaces) in an Enterprise organization.

    Args:
        token (str): The Slack API token with the required admin.teams:read scope.
        cursor (str, optional): Cursor for paginated results.
        limit (int, optional): Maximum number of results to return per page.

    Returns:
        Dict[str, Any]: The response from the Slack API containing teams or error details.
    """
    url = "https://slack.com/api/admin.teams.list"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "cursor": cursor,
        "limit": limit,
    }

    # Remove None values from payload
    payload = {k: v for k, v in payload.items() if v is not None}

    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"HTTP request failed: {str(e)}"}
