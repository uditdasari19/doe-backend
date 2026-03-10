import requests
from typing import Dict, Any, Optional
from langchain_core.tools import tool
from langchain.schema.runnable import RunnableConfig


@tool
def list_idp_groups_for_channel_tool(
    token: str,
    channel_id: str,
    team_id: Optional[str] = None,
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Fetch a list of IDP groups linked to a private channel.

    Args:
        token (str): The Slack API token with the required admin.conversations:read scope.
        channel_id (str): The ID of the private channel to fetch linked IDP groups for.
        team_id (str, optional): The workspace ID to filter by, if applicable.

    Returns:
        Dict[str, Any]: The response from the Slack API containing IDP group details or error information.
    """
    if not channel_id:
        return {"error": "channel_id is required."}

    url = "https://slack.com/api/admin.conversations.restrictAccess.listGroups"
    headers = {
        "Authorization": f"Bearer {token}",
    }
    params = {
        "channel_id": channel_id,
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
