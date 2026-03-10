import requests
from typing import Dict, Any, Optional
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig


@tool
def list_usergroup_channels_tool(
    token: str,
    usergroup_id: str,
    include_num_members: Optional[bool] = None,
    team_id: Optional[str] = None,
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    List channels linked to an org-level IDP group (user group).

    Args:
        token (str): The Slack API token with the required admin.usergroups:read scope.
        usergroup_id (str): The ID of the IDP group to list channels for.
        include_num_members (bool, optional): Whether to include the number of members in each channel.
        team_id (str, optional): The ID of the workspace to scope the request to.

    Returns:
        Dict[str, Any]: The response from the Slack API containing linked channels or error details.
    """
    url = "https://slack.com/api/admin.usergroups.listChannels"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "usergroup_id": usergroup_id,
        "include_num_members": include_num_members,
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
