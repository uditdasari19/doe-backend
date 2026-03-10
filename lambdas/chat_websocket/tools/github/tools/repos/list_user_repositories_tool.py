from typing import Dict, Optional, Union, List
from langchain_core.tools import tool
from tools.github.utils.repositories import list_user_repositories
from langchain.schema.runnable import RunnableConfig


@tool
def list_user_repositories_tool(
    user_id: str,
    config: RunnableConfig = None,
) -> Dict[str, Optional[Union[str, int, List[Dict[str, str]]]]]:
    """
    List all repositories for the authenticated user.

    Args:
        user_id (str): The user ID for whom to list the GitHub repositories. Example: "user123"

    Returns:
        dict: A dictionary containing the status of the operation and the list of repositories.
            - status (str): "success" or "error"
            - repos (list of dict, optional): List of repositories with 'name' and 'url'.
            - error (str, optional): Error message in case of failure.
    """
    print(f"Listing GitHub repositories for user: {user_id}")
    try:
        result = list_user_repositories(user_id)
        return {
            "status": "success",
            "repos": result["data"]
        }
    except Exception as e:
        return {"status": "error", "error": f"Failed to list GitHub repositories: {str(e)}"}
