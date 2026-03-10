import requests
from typing import Dict, Any
from langchain_core.tools import tool
from langchain.schema.runnable import RunnableConfig


@tool
def fetch_workspace_settings_tool(
    token: str,
    team_id: str,
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Fetch settings information for a workspace.

    Args:
        token (str): The Slack API token with the required admin.teams:read scope.
        team_id (str): The ID of the workspace to fetch settings for.

    Returns:
        Dict[str, Any]: The response from the Slack API containing workspace settings or error details.
    """
    url = "https://slack.com/api/admin.teams.settings.info"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "team_id": team_id
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"HTTP request failed: {str(e)}"}
