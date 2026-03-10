from langchain_core.tools import tool
from langchain_core.runnables.config import RunnableConfig
from tools.gitlab.utils.issues import get_single_issue


@tool
def get_single_issue_tool(
    user_id: str,
    issue_id: str,
    config: RunnableConfig = None,
) -> dict:
    """
    Get a single GitLab issue by its ID.

    Args:
        user_id (str): The user ID for authentication.
        issue_id (str): The ID of the issue.

    Returns:
        dict: Status and issue details (title, description, URL).
    """
    try:
        result = get_single_issue(user_id, issue_id)
        return result
    except Exception as e:
        return {"status": "error", "error": str(e)}
