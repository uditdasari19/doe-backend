from typing import Dict, Union
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.github.utils.branches import get_repository_branch


@tool
def get_repository_branch_tool(
    user_id: str,
    owner: str,
    repo: str,
    branch: str,
    config: RunnableConfig = None,
) -> Dict[str, Union[str, Dict[str, str]]]:
    """
    Get information about a specific branch in a GitHub repository.

    Args:
        user_id (str): The user ID for fetching credentials.
        owner (str): The account owner of the repository.
        repo (str): The repository name.
        branch (str): The name of the branch to fetch.

    Returns:
        dict: A dictionary with the status and branch details.
    """
    print(f"Listing GitHub branch {branch} in repository {repo}")
    try:
        result = get_repository_branch(user_id, owner, repo, branch)
        return {"status": "success", "branch": result["branch"]}
    except Exception as e:
        return {"status": "error", "error": f"Failed to get GitHub branch: {str(e)}"}
