from typing import Dict, Union
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.gitlab.utils.commits import get_commit_comments


@tool
def get_commit_comments_tool(
    user_id: str,
    project_id: Union[str, int],
    sha: str,
    config: RunnableConfig = None,
) -> Dict:
    """
    Retrieves the comments of a specific commit from a GitLab project repository.

    Args:
        user_id (str): The authenticated user ID for fetching credentials.
        project_id (Union[str, int]): The ID or URL-encoded path of the project.
        sha (str): The SHA of the commit to retrieve comments for.

    Returns:
        Dict: A dictionary with commit comments or error information.
    """
    try:
        result = get_commit_comments(user_id=user_id, project_id=project_id, sha=sha)

        if not result.get("success"):
            return {"status": "error", "message": result.get("message")}

        return {
            "status": "success",
            "message": result.get("message"),
            "comments": result.get("comments", []),
        }

    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to retrieve commit comments: {str(e)}",
        }
