import requests
from typing import Dict, Any, List, Optional
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig


@tool
def search_channels_tool(
    token: str,
    query: Optional[str] = None,
    connected_team_ids: Optional[List[str]] = None,
    cursor: Optional[str] = None,
    limit: Optional[int] = None,
    search_channel_types: Optional[List[str]] = None,
    sort: Optional[str] = None,
    sort_dir: Optional[str] = None,
    team_ids: Optional[List[str]] = None,
    total_count_only: Optional[bool] = False,
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Search for public or private channels in an Enterprise organization.

    Args:
        token (str): The Slack API token with the required admin.conversations:read scope.
        query (str, optional): The search query string.
        connected_team_ids (List[str], optional): List of team IDs the channels are connected to.
        cursor (str, optional): Cursor for paginated results.
        limit (int, optional): Maximum number of results to return per page.
        search_channel_types (List[str], optional): Types of channels to include (e.g., ["public_channel", "private_channel"]).
        sort (str, optional): Sort order (e.g., "name", "created").
        sort_dir (str, optional): Direction of sort ("asc" or "desc").
        team_ids (List[str], optional): List of team IDs to filter channels.
        total_count_only (bool, optional): Whether to return only the total count of channels.

    Returns:
        Dict[str, Any]: The response from the Slack API containing channel search results or error details.
    """
    url = "https://slack.com/api/admin.conversations.search"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "query": query,
        "connected_team_ids": (
            ",".join(connected_team_ids) if connected_team_ids else None
        ),
        "cursor": cursor,
        "limit": limit,
        "search_channel_types": (
            ",".join(search_channel_types) if search_channel_types else None
        ),
        "sort": sort,
        "sort_dir": sort_dir,
        "team_ids": ",".join(team_ids) if team_ids else None,
        "total_count_only": total_count_only,
    }

    # Remove None values from payload
    payload = {k: v for k, v in payload.items() if v is not None}

    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"HTTP request failed: {str(e)}"}
