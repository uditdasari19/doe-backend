import requests
from typing import List, Dict, Any
from langchain_core.tools import tool
from langchain.schema.runnable import RunnableConfig


@tool
def get_user_session_settings_tool(
    token: str,
    user_ids: List[str],
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Get user-specific session settings for the provided user IDs.

    Args:
        token (str): Slack API token with the required admin.users:read scope.
        user_ids (List[str]): List of user IDs to fetch session settings for.

    Returns:
        Dict[str, Any]: The response from Slack API containing session settings or error information.
    """
    url = "https://slack.com/api/admin.users.session.getSettings"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    payload = {"user_ids": user_ids}

    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Request failed: {str(e)}"}
