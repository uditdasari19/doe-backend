from typing import Dict, Optional, Union, List
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.github.utils.issues import list_issues_in_repository


@tool
def list_repo_issues_tool(
    user_id: str,
    repo_owner: str,
    repo_name: str,
    config: RunnableConfig = None,
) -> Dict[str, Optional[Union[str, int, List[Dict[str, str]]]]]:
    """
    List all issues for a given GitHub repository.

    Args:
        user_id (str): The user ID.
        repo_owner (str): The account owner of the repository. The name is not case sensitive.
        repo_name (str): The name of the GitHub repository to list issues from.

    Returns:
        dict: A dictionary containing the status of the operation and the list of issues.
            - status (str): "success" or "error"
            - issues (list of dict, optional): List of issues with 'title', 'url', and 'state'.
            - error (str, optional): Error message in case of failure.
    """
    print(f"Listing GitHub issues in repository: {repo_name}")
    try:
        result = list_issues_in_repository(user_id, repo_owner, repo_name)
        return {"status": "success", "issues": result["issues"]}
    except Exception as e:
        return {"status": "error", "error": f"Failed to list GitHub issues: {str(e)}"}
