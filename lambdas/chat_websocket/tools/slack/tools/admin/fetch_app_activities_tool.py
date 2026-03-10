import requests
from typing import Dict, Any, Optional
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig


@tool
def fetch_app_activities_tool(
    token: str,
    app_id: Optional[str] = None,
    component_id: Optional[str] = None,
    component_type: Optional[str] = None,
    cursor: Optional[str] = None,
    limit: Optional[int] = None,
    log_event_type: Optional[str] = None,
    max_date_created: Optional[int] = None,
    min_date_created: Optional[int] = None,
    min_log_level: Optional[str] = None,
    sort_direction: Optional[str] = None,
    source: Optional[str] = None,
    team_id: Optional[str] = None,
    trace_id: Optional[str] = None,
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Fetch app activity logs from Slack using the admin.apps.activities.list API.

    Args:
        token (str): The Slack API token with the required admin.app_activities:read scope.
        app_id (str, optional): Filter by a specific app ID.
        component_id (str, optional): Filter by a specific component ID.
        component_type (str, optional): Filter by a specific component type.
        cursor (str, optional): The cursor for paginated results.
        limit (int, optional): The number of results to return. Default is set by Slack API.
        log_event_type (str, optional): Filter by specific log event type.
        max_date_created (int, optional): Filter activities created before this UNIX timestamp.
        min_date_created (int, optional): Filter activities created after this UNIX timestamp.
        min_log_level (str, optional): Filter by minimum log level.
        sort_direction (str, optional): Sort order of results ('asc' or 'desc').
        source (str, optional): Filter by source.
        team_id (str, optional): Filter by team ID.
        trace_id (str, optional): Filter by trace ID.

    Returns:
        Dict[str, Any]: The response from the Slack API containing app activities or error details.
    """
    url = "https://slack.com/api/admin.apps.activities.list"
    headers = {"Authorization": f"Bearer {token}"}
    params = {
        "app_id": app_id,
        "component_id": component_id,
        "component_type": component_type,
        "cursor": cursor,
        "limit": limit,
        "log_event_type": log_event_type,
        "max_date_created": max_date_created,
        "min_date_created": min_date_created,
        "min_log_level": min_log_level,
        "sort_direction": sort_direction,
        "source": source,
        "team_id": team_id,
        "trace_id": trace_id,
    }

    # Remove None values from params
    params = {k: v for k, v in params.items() if v is not None}

    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"HTTP request failed: {str(e)}"}
