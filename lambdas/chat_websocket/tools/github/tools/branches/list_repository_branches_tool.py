from typing import Dict, Optional, Union
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.github.utils.branches import list_repository_branches


@tool
def list_repository_branches_tool(
    user_id: str,
    owner: str,
    repo: str,
    protected: Optional[bool] = None,
    per_page: int = 30,
    page: int = 1,
    config: RunnableConfig = None,
) -> Dict[str, Union[str, Dict[str, str]]]:
    """
    List GitHub branches for a given repository.

    Args:
        user_id (str): The user ID for fetching credentials.
        owner (str): The account owner of the repository.
        repo (str): The repository name.
        protected (bool, optional): Filter protected branches. Default is None.
        per_page (int, optional): Number of results per page. Default is 30.
        page (int, optional): Page number. Default is 1.

    Returns:
        dict: A dictionary with the status and a list of branches.
    """
    print(f"Listing GitHub branches in repository: {repo}")
    try:
        result = list_repository_branches(
            user_id, owner, repo, protected, per_page, page
        )
        return {"status": "success", "branches": result["branches"]}
    except Exception as e:
        return {"status": "error", "error": f"Failed to list GitHub branches: {str(e)}"}
