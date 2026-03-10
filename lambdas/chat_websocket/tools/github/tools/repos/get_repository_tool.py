from typing import Dict, Union
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.github.utils.repositories import get_repository


@tool
def get_repository_tool(
    user_id: str,
    owner: str,
    repo_name: str,
    config: RunnableConfig = None,
) -> Dict[str, Union[str, Dict[str, str]]]:
    """
    Fetch details of a specific repository.

    Args:
        user_id (str): The user ID to fetch credentials.
        owner (str): The owner of the repository.
        repo_name (str): The name of the repository to retrieve.

    Returns:
        dict: A dictionary with the status and details of the repository.
    """
    try:
        result = get_repository(user_id, owner, repo_name)
        return {"status": "success", "repo": result["repo"]}
    except Exception as e:
        return {
            "status": "error",
            "error": f"Failed to fetch GitHub repository: {str(e)}",
        }
