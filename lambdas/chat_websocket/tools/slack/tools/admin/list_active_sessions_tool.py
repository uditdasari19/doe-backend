import requests
from typing import Dict, Any
from langchain_core.tools import tool
from langchain.schema.runnable import RunnableConfig


@tool
def list_active_sessions_tool(
    token: str,
    user_id: str = None,
    team_id: str = None,
    cursor: str = None,
    limit: int = None,
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    List active user sessions in the Slack organization.

    Args:
        token (str): Slack API token with the required admin.users:read scope.
        user_id (str, optional): The user ID to fetch active sessions for.
        team_id (str, optional): The team ID to fetch active sessions for (required if user_id is provided).
        cursor (str, optional): Pagination cursor.
        limit (int, optional): Number of results to fetch per page.

    Returns:
        Dict[str, Any]: The response from the Slack API containing active sessions or error information.
    """
    url = "https://slack.com/api/admin.users.session.list"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    payload = {
        "user_id": user_id,
        "team_id": team_id,
        "cursor": cursor,
        "limit": limit
    }
    # Remove keys with None values
    payload = {k: v for k, v in payload.items() if v is not None}

    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Request failed: {str(e)}"}
