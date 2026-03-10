import requests
from typing import Dict, Any
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig


@tool
def get_conversation_preferences_tool(
    token: str, channel_id: str, config: RunnableConfig = None
) -> Dict[str, Any]:
    """
    Fetch conversation preferences for a public or private channel.

    Args:
        token (str): The Slack API token with the required admin.conversations:read scope.
        channel_id (str): The ID of the channel to fetch preferences for.

    Returns:
        Dict[str, Any]: The response from the Slack API containing conversation preferences or error details.
    """
    if not channel_id:
        return {"error": "channel_id is required."}

    url = "https://slack.com/api/admin.conversations.getConversationPrefs"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {"channel_id": channel_id}

    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"HTTP request failed: {str(e)}"}
