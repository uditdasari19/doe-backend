from typing import Dict, Union
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.github.utils.repositories import list_organization_repositories


@tool
def list_organization_repositories_tool(
    user_id: str,
    organization: str,
    repo_type: str = "all",
    config: RunnableConfig = None,
) -> Dict[str, Union[str, Dict[str, str]]]:
    """
    List GitHub repositories for a given organization.

    Args:
        user_id (str): The user ID to fetch credentials.
        organization (str): The name of the GitHub organization.
        repo_type (str): The type of repositories to return (default is 'all').

    Returns:
        dict: A dictionary with the status and a list of repositories.
    """
    try:
        result = list_organization_repositories(user_id, organization, repo_type)
        return {"status": "success", "repos": result["repos"]}
    except Exception as e:
        return {
            "status": "error",
            "error": f"Failed to list GitHub organization repositories: {str(e)}",
        }
