from typing import Optional, Dict, Union
from langchain_core.tools import tool
from tools.gitlab.utils.branches import list_repository_branches
from langchain.schema.runnable import RunnableConfig


@tool
def list_repository_branches_tool(
    user_id: str,
    project_id: Union[str, int],
    search: Optional[str] = None,
    regex: Optional[str] = None,
    config: RunnableConfig = None,
) -> Dict:
    """
    List repository branches of a GitLab project.

    Args:
        user_id (str): The authenticated user ID for fetching credentials.
        project_id (Union[str, int]): The ID or URL-encoded path of the project.
        search (Optional[str]): A search term to filter branch names.
        regex (Optional[str]): A regular expression to filter branch names.

    Returns:
        Dict: A dictionary with the list of branches or error details.
    """
    try:
        result = list_repository_branches(
            user_id=user_id,
            project_id=project_id,
            search=search,
            regex=regex
        )

        if not result.get("success"):
            return {
                "status": "error",
                "message": result.get("message")
            }

        return {
            "status": "success",
            "message": result.get("message"),
            "branches": result.get("branches", [])
        }

    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to list repository branches: {str(e)}"
        }
