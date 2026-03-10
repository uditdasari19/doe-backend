import requests
from typing import Dict, Any, Optional
from langchain_core.tools import tool
from langchain.schema.runnable import RunnableConfig


@tool
def list_workspace_owners_tool(
    token: str,
    team_id: str,
    cursor: Optional[str] = None,
    limit: Optional[int] = None,
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Fetch all owners of a given workspace.

    Args:
        token (str): The Slack API token with the required admin.teams:read scope.
        team_id (str): The ID of the workspace to list owners for.
        cursor (str, optional): Cursor for paginated results.
        limit (int, optional): Maximum number of results to return per page.

    Returns:
        Dict[str, Any]: The response from the Slack API containing owner IDs or error details.
    """
    url = "https://slack.com/api/admin.teams.owners.list"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/x-www-form-urlencoded",
    }
    params = {
        "team_id": team_id,
        "cursor": cursor,
        "limit": limit,
    }

    # Remove None values from params
    params = {k: v for k, v in params.items() if v is not None}

    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"HTTP request failed: {str(e)}"}
