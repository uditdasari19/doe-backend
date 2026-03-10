import requests
from typing import Dict, Any, Optional
from langchain_core.tools import tool
from langchain.schema.runnable import RunnableConfig


@tool
def list_custom_emoji_tool(
    token: str,
    cursor: Optional[str] = None,
    limit: Optional[int] = None,
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Fetch the custom emoji for an Enterprise Grid organization.

    Args:
        token (str): The Slack API token with the required admin.teams:read scope.
        cursor (str, optional): Cursor for paginated results.
        limit (int, optional): Maximum number of results to return per page.

    Returns:
        Dict[str, Any]: The response from the Slack API containing custom emoji details or error information.
    """
    url = "https://slack.com/api/admin.emoji.list"
    headers = {
        "Authorization": f"Bearer {token}",
    }
    params = {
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
