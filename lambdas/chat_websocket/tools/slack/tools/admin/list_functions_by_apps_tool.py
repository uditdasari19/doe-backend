import requests
from typing import Dict, Any, List, Optional
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig


@tool
def list_functions_by_apps_tool(
    token: str,
    app_ids: List[str],
    cursor: Optional[str] = None,
    limit: Optional[int] = None,
    team_id: Optional[str] = None,
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Fetch functions installed by a set of app IDs.

    Args:
        token (str): The Slack API token with the required admin.workflows:read scope.
        app_ids (List[str]): List of app IDs to fetch functions for (maximum 50).
        cursor (str, optional): Cursor for paginated results.
        limit (int, optional): Maximum number of results to return per page.
        team_id (str, optional): Filter by a specific workspace ID.

    Returns:
        Dict[str, Any]: The response from the Slack API containing functions or error details.
    """
    if not app_ids:
        return {"error": "app_ids is required and must include at least one app ID."}

    if len(app_ids) > 50:
        return {"error": "The number of app IDs cannot exceed 50."}

    url = "https://slack.com/api/admin.functions.list"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "app_ids": ",".join(app_ids),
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
