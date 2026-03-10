import requests
from typing import Dict, Any, Optional
from langchain_core.tools import tool
from langchain.schema.runnable import RunnableConfig


@tool
def get_auth_policy_entities_tool(
    token: str,
    policy_name: str,
    cursor: Optional[str] = None,
    entity_type: Optional[str] = None,
    limit: Optional[int] = None,
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Fetch entities assigned to a specific authentication policy.

    Args:
        token (str): The Slack API token with the required admin.users:read scope.
        policy_name (str): The name of the policy to fetch entities for (e.g., "email_password").
        cursor (str, optional): Cursor for paginated results.
        entity_type (str, optional): The type of entity to fetch (currently users only).
        limit (int, optional): The maximum number of results to return.

    Returns:
        Dict[str, Any]: The response from the Slack API containing entities or error details.
    """
    if not policy_name:
        return {"error": "policy_name is required."}

    url = "https://slack.com/api/admin.auth.policy.getEntities"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "policy_name": policy_name,
        "cursor": cursor,
        "entity_type": entity_type,
        "limit": limit,
    }

    # Remove None values from payload
    payload = {k: v for k, v in payload.items() if v is not None}

    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"HTTP request failed: {str(e)}"}
