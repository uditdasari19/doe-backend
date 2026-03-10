from typing import Optional, Dict, Union, List
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.gitlab.utils.projects import list_projects


@tool
def list_projects_tool(
    user_id: Optional[str] = None,
    archived: Optional[bool] = None,
    membership: Optional[bool] = None,
    owned: Optional[bool] = None,
    order_by: str = "created_at",
    sort: str = "desc",
    search: Optional[str] = None,
    visibility: Optional[str] = None,
    statistics: bool = False,
    with_issues_enabled: Optional[bool] = None,
    with_merge_requests_enabled: Optional[bool] = None,
    simple: bool = True,
    per_page: int = 20,
    page: int = 1,
    config: RunnableConfig = None,
) -> Dict[str, Optional[Union[str, int, List[Dict[str, Union[str, int, dict]]]]]]:
    """
    List visible GitLab projects for the authenticated user or public projects.

    Args:
        user_id (str, optional): User ID for fetching credentials. Optional if fetching public projects.
        archived (bool, optional): Filter by archived status.
        membership (bool, optional): Limit to projects where the user is a member.
        owned (bool, optional): Limit to projects owned by the current user.
        order_by (str): Field to order results by (id, name, created_at, updated_at, star_count).
        sort (str): Sort order ('asc' or 'desc').
        search (str, optional): Search term to filter projects by name, path, or description.
        visibility (str, optional): Filter by visibility ('public', 'internal', 'private').
        statistics (bool): Include project statistics (requires Reporter role or higher).
        with_issues_enabled (bool, optional): Filter by projects with issues feature enabled.
        with_merge_requests_enabled (bool, optional): Filter by projects with merge requests feature enabled.
        simple (bool): Return only limited fields (recommended for public projects).
        per_page (int): Number of results per page (max 100).
        page (int): Page number to retrieve.

    Returns:
        dict: A dictionary containing the search results with the following keys:
            - status (str): The status of the operation ("success" or "error").
            - count (int, optional): The number of projects found (based on the current page).
            - projects (list of dict, optional): List of project information.
            - error (str, optional): An error message if the operation failed.
    """
    print(f"Listing projects with user_id: {user_id}, search: {search}, page: {page}")
    try:
        result = list_projects(
            user_id=user_id,
            archived=archived,
            membership=membership,
            owned=owned,
            order_by=order_by,
            sort=sort,
            search=search,
            visibility=visibility,
            statistics=statistics,
            with_issues_enabled=with_issues_enabled,
            with_merge_requests_enabled=with_merge_requests_enabled,
            simple=simple,
            per_page=per_page,
            page=page,
        )

        if "error" in result:
            return {
                "status": "error",
                "error": result.get("message", "Unknown error occurred."),
                "status_code": result.get("status_code"),
            }

        projects = [
            {
                "id": project.get("id"),
                "name": project.get("name"),
                "description": project.get("description"),
                "visibility": project.get("visibility"),
                "created_at": project.get("created_at"),
                "last_activity_at": project.get("last_activity_at"),
                "web_url": project.get("web_url"),
            }
            for project in result
        ]

        return {"status": "success", "count": len(projects), "projects": projects}

    except Exception as e:
        return {"status": "error", "error": f"Failed to list projects: {str(e)}"}
