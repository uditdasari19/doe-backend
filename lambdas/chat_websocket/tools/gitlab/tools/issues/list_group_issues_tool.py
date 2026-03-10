from langchain_core.tools import tool
from langchain.schema.runnable import RunnableConfig
from tools.gitlab.utils.issues import list_group_issues


@tool
def list_group_issues_tool(
    user_id: str,
    group_id: str,
    state: str = "opened",
    assignee: str = None,
    labels: str = None,
    per_page: int = 30,
    page: int = 1,
    config: RunnableConfig = None,
) -> dict:
    """
    List issues in a specific GitLab group.

    Args:
        user_id (str): The user ID for authentication.
        group_id (str): The ID or path of the group.
        state (str): State of issues ('opened', 'closed', 'all'). Default is 'opened'.
        assignee (str, optional): The assignee of the issue.
        labels (str, optional): Comma-separated list of label names.
        per_page (int, optional): Number of results per page. Default is 30.
        page (int, optional): Page number to fetch. Default is 1.

    Returns:
        dict: Status and list of issues (title and URL).
    """
    try:
        result = list_group_issues(
            user_id, group_id, state, assignee, labels, per_page, page
        )
        return result
    except Exception as e:
        return {"status": "error", "error": str(e)}
