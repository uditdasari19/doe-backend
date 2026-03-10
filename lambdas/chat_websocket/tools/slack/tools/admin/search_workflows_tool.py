import requests
from typing import Dict, Any, List, Optional
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig


@tool
def search_workflows_tool(
    token: str,
    app_id: Optional[str] = None,
    collaborator_ids: Optional[List[str]] = None,
    cursor: Optional[str] = None,
    is_sales_elevate: Optional[bool] = None,
    limit: Optional[int] = None,
    no_collaborators: Optional[bool] = None,
    num_trigger_ids: Optional[int] = None,
    query: Optional[str] = None,
    sort: Optional[str] = None,
    sort_dir: Optional[str] = None,
    source: Optional[str] = None,
    trigger_type_id: Optional[str] = None,
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Search workflows within a team or enterprise.

    Args:
        token (str): The Slack API token with the required admin.workflows:read scope.
        app_id (str, optional): Filter by app ID.
        collaborator_ids (List[str], optional): Filter by collaborator user IDs.
        cursor (str, optional): Cursor for paginated results.
        is_sales_elevate (bool, optional): Filter for sales elevate workflows.
        limit (int, optional): Maximum number of results to return per page.
        no_collaborators (bool, optional): Filter workflows without collaborators.
        num_trigger_ids (int, optional): Fetch workflows with a specific number of triggers.
        query (str, optional): Search query string.
        sort (str, optional): Sort field (e.g., "name", "created").
        sort_dir (str, optional): Direction of sort ("asc" or "desc").
        source (str, optional): Filter by workflow source.
        trigger_type_id (str, optional): Filter by specific trigger type.

    Returns:
        Dict[str, Any]: The response from the Slack API containing workflow details or error information.
    """
    url = "https://slack.com/api/admin.workflows.search"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "app_id": app_id,
        "collaborator_ids": collaborator_ids,
        "cursor": cursor,
        "is_sales_elevate": is_sales_elevate,
        "limit": limit,
        "no_collaborators": no_collaborators,
        "num_trigger_ids": num_trigger_ids,
        "query": query,
        "sort": sort,
        "sort_dir": sort_dir,
        "source": source,
        "trigger_type_id": trigger_type_id,
    }

    # Remove None values from payload
    payload = {k: v for k, v in payload.items() if v is not None}

    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"HTTP request failed: {str(e)}"}
