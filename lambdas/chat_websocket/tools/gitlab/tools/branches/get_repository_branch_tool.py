from typing import Dict, Union
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.gitlab.utils.branches import get_repository_branch


@tool
def get_repository_branch_tool(
    user_id: str,
    project_id: Union[str, int],
    branch_name: str,
    config: RunnableConfig = None,
) -> Dict:
    """
    Retrieve details of a specific repository branch from a GitLab project.

    Args:
        user_id (str): The authenticated user ID for fetching credentials.
        project_id (Union[str, int]): The ID or URL-encoded path of the project.
        branch_name (str): The name of the branch to retrieve.

    Returns:
        Dict: A dictionary containing the branch details or error information.
    """
    try:
        result = get_repository_branch(
            user_id=user_id, project_id=project_id, branch_name=branch_name
        )

        if not result.get("success"):
            return {"status": "error", "message": result.get("message")}

        return {
            "status": "success",
            "message": result.get("message"),
            "branch": result.get("branch"),
        }

    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to retrieve branch details: {str(e)}",
        }
