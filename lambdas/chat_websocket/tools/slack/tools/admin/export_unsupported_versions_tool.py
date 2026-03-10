import requests
from typing import Dict, Any
from langchain_core.tools import tool
from langchain.schema.runnable import RunnableConfig


@tool
def export_unsupported_versions_tool(
    token: str,
    date_end_of_support: int = None,
    date_sessions_started: int = None,
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Export a zipped CSV file of users using unsupported software within a workspace.

    Args:
        token (str): Slack API token with the required admin.users:read scope.
        date_end_of_support (int, optional): Filter by software unsupported after this date (UNIX timestamp).
        date_sessions_started (int, optional): Filter by sessions started after this date (UNIX timestamp).

    Returns:
        Dict[str, Any]: The response from the Slack API indicating success or failure.
    """
    url = "https://slack.com/api/admin.users.unsupportedVersions.export"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    params = {
        "date_end_of_support": date_end_of_support,
        "date_sessions_started": date_sessions_started
    }
    # Remove keys with None values
    params = {k: v for k, v in params.items() if v is not None}

    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Request failed: {str(e)}"}
