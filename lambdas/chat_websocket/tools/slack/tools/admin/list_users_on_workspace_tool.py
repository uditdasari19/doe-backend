import requests
from typing import Dict, Any, Optional
from langchain_core.tools import tool
from langchain.schema.runnable import RunnableConfig


@tool
def list_users_on_workspace_tool(
    token: str,
    cursor: Optional[str] = None,
    include_deactivated_user_workspaces: Optional[bool] = None,
    is_active: Optional[bool] = None,
    limit: Optional[int] = None,
    team_id: Optional[str] = None,
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    List users on a workspace in Slack.

    Args:
        token (str): Slack API token with the required admin.users:read scope.
        cursor (str, optional): Cursor for pagination.
        include_deactivated_user_workspaces (bool, optional): Include workspaces for deactivated users.
        is_active (bool, optional): Filter users by active status.
        limit (int, optional): Number of users to retrieve in a single call.
        team_id (str, optional): ID of the team to scope the request to.

    Returns:
        Dict[str, Any]: The response from Slack API containing user details or error information.
    """
    url = "https://slack.com/api/admin.users.list"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    payload = {
        "cursor": cursor,
        "include_deactivated_user_workspaces": include_deactivated_user_workspaces,
        "is_active": is_active,
        "limit": limit,
        "team_id": team_id
    }

    # Remove None values from payload
    payload = {key: value for key, value in payload.items() if value is not None}

    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Request failed: {str(e)}"}
