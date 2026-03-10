import requests
from typing import Dict, Any, Optional
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig


@tool
def list_restricted_apps_tool(
    token: str,
    certified: Optional[bool] = None,
    cursor: Optional[str] = None,
    enterprise_id: Optional[str] = None,
    limit: Optional[int] = None,
    team_id: Optional[str] = None,
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Fetch a list of restricted apps for a Slack workspace or organization.

    Args:
        token (str): The Slack API token with the required admin.apps:read scope.
        certified (bool, optional): Filter for Slack-certified apps (true or false).
        cursor (str, optional): Cursor for paginated results.
        enterprise_id (str, optional): ID of the Enterprise Grid organization.
                                       Cannot be used together with team_id.
        limit (int, optional): Maximum number of results to return.
        team_id (str, optional): Workspace ID to filter by. Cannot be used with enterprise_id.

    Returns:
        Dict[str, Any]: The response from the Slack API containing the list of restricted apps or error details.
    """
    if enterprise_id and team_id:
        return {"error": "enterprise_id and team_id cannot be used together."}

    url = "https://slack.com/api/admin.apps.restricted.list"
    headers = {"Authorization": f"Bearer {token}"}
    params = {
        "certified": str(certified).lower() if certified is not None else None,
        "cursor": cursor,
        "enterprise_id": enterprise_id,
        "limit": limit,
        "team_id": team_id,
    }

    # Remove None values from params
    params = {k: v for k, v in params.items() if v is not None}

    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"HTTP request failed: {str(e)}"}
