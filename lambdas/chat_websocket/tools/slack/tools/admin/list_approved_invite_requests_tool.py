import requests
from typing import Dict, Any, Optional
from langchain_core.tools import tool
from langchain.schema.runnable import RunnableConfig


@tool
def list_approved_invite_requests_tool(
    token: str,
    cursor: Optional[str] = None,
    limit: Optional[int] = None,
    team_id: Optional[str] = None,
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Fetch all approved workspace invite requests.

    Args:
        token (str): The Slack API token with the required admin.invites:read scope.
        cursor (str, optional): Cursor for paginated results.
        limit (int, optional): Maximum number of results to return per page.
        team_id (str, optional): The workspace ID to filter approved invite requests by.

    Returns:
        Dict[str, Any]: The response from the Slack API containing approved invite requests or error details.
    """
    url = "https://slack.com/api/admin.inviteRequests.approved.list"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "cursor": cursor,
        "limit": limit,
        "team_id": team_id,
    }

    # Remove None values from payload
    payload = {k: v for k, v in payload.items() if v is not None}

    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"HTTP request failed: {str(e)}"}
