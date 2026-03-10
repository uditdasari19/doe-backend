import requests
from typing import Dict, Any
from langchain_core.tools import tool
from langchain.schema.runnable import RunnableConfig


@tool
def get_conversation_retention_policy_tool(
    token: str,
    channel_id: str,
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Fetch the retention policy for a specific conversation.

    Args:
        token (str): The Slack API token with the required admin.conversations:read scope.
        channel_id (str): The ID of the conversation to fetch the retention policy for.

    Returns:
        Dict[str, Any]: The response from the Slack API containing retention policy details or error details.
    """
    if not channel_id:
        return {"error": "channel_id is required."}

    url = "https://slack.com/api/admin.conversations.getCustomRetention"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "channel_id": channel_id
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"HTTP request failed: {str(e)}"}
