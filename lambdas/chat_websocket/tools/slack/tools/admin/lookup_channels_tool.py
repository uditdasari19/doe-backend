import requests
from typing import Dict, Any, List, Optional
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig


@tool
def lookup_channels_tool(
    token: str,
    last_message_activity_before: int,
    team_ids: List[str],
    cursor: Optional[str] = None,
    limit: Optional[int] = None,
    max_member_count: Optional[int] = None,
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Fetch channels on a given team using specified filters.

    Args:
        token (str): The Slack API token with the required admin.conversations:read scope.
        last_message_activity_before (int): Filter by public channels where the most recent message was sent before this timestamp (UNIX time).
        team_ids (List[str]): List of team IDs to filter by.
        cursor (str, optional): Cursor for paginated results.
        limit (int, optional): Maximum number of results to return per page.
        max_member_count (int, optional): Filter by channels with fewer than this number of members.

    Returns:
        Dict[str, Any]: The response from the Slack API containing channels or error details.
    """
    if not team_ids or not last_message_activity_before:
        return {"error": "team_ids and last_message_activity_before are required."}

    url = "https://slack.com/api/admin.conversations.lookup"
    headers = {
        "Authorization": f"Bearer {token}",
    }
    params = {
        "last_message_activity_before": last_message_activity_before,
        "team_ids": ",".join(team_ids),
        "cursor": cursor,
        "limit": limit,
        "max_member_count": max_member_count,
    }

    # Remove None values from params
    params = {k: v for k, v in params.items() if v is not None}

    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"HTTP request failed: {str(e)}"}
