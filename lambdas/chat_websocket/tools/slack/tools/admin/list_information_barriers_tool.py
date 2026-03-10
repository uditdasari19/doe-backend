import requests
from typing import Dict, Any, Optional
from langchain_core.tools import tool
from langchain.schema.runnable import RunnableConfig


@tool
def list_information_barriers_tool(
    token: str,
    cursor: Optional[str] = None,
    limit: Optional[int] = None,
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Fetch a list of all information barriers for an organization.

    Args:
        token (str): The Slack API token with the required admin.barriers:read scope.
        cursor (str, optional): Cursor for paginated results.
        limit (int, optional): Maximum number of results to return per page (recommended <= 200).

    Returns:
        Dict[str, Any]: The response from the Slack API containing the list of information barriers or error details.
    """
    url = "https://slack.com/api/admin.barriers.list"
    headers = {"Authorization": f"Bearer {token}"}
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
