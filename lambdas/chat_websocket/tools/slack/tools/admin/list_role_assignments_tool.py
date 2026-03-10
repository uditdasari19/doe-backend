import requests
from typing import Dict, Any, Optional, List
from langchain_core.tools import tool
from langchain.schema.runnable import RunnableConfig


@tool
def list_role_assignments_tool(
    token: str,
    cursor: Optional[str] = None,
    entity_ids: Optional[List[str]] = None,
    limit: Optional[int] = None,
    role_ids: Optional[List[str]] = None,
    sort_dir: Optional[str] = None,
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Fetch all role assignments across an organization or filter by specific roles or entities.

    Args:
        token (str): The Slack API token with the required admin.roles:read scope.
        cursor (str, optional): Cursor for paginated results.
        entity_ids (List[str], optional): List of entity IDs to filter assignments by.
        limit (int, optional): Maximum number of results to return per page.
        role_ids (List[str], optional): List of role IDs to filter assignments by.
        sort_dir (str, optional): Sort direction for the results (e.g., 'asc' or 'desc').

    Returns:
        Dict[str, Any]: The response from the Slack API containing role assignments or error details.
    """
    url = "https://slack.com/api/admin.roles.listAssignments"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "cursor": cursor,
        "entity_ids": entity_ids,
        "limit": limit,
        "role_ids": role_ids,
        "sort_dir": sort_dir,
    }

    # Remove None values from payload
    payload = {k: v for k, v in payload.items() if v is not None}

    try:
        response = requests.get(url, headers=headers, params=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"HTTP request failed: {str(e)}"}
