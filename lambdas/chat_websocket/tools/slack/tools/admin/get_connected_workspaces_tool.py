import requests
from typing import Dict, Any, Optional
from langchain_core.tools import tool
from langchain.schema.runnable import RunnableConfig


@tool
def get_connected_workspaces_tool(
    token: str,
    channel_id: str,
    cursor: Optional[str] = None,
    limit: Optional[int] = None,
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Fetch the workspaces connected to a given public or private channel.

    Args:
        token (str): The Slack API token with the required admin.conversations:read scope.
        channel_id (str): The ID of the channel to fetch connected workspaces for.
        cursor (str, optional): Cursor for paginated results.
        limit (int, optional): Maximum number of results to return per page.

    Returns:
        Dict[str, Any]: The response from the Slack API containing connected workspaces or error details.
    """
    if not channel_id:
        return {"error": "channel_id is required."}

    url = "https://slack.com/api/admin.conversations.getTeams"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "channel_id": channel_id,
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
