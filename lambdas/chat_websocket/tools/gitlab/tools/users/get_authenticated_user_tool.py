from typing import Dict
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.gitlab.utils.users import get_authenticated_user


@tool
def get_authenticated_user_tool(user_id: str, config: RunnableConfig = None) -> Dict:
    """
    Retrieves the authenticated user's information from GitLab.

    Args:
        user_id (str): The user ID to fetch credentials.

    Returns:
        Dict: A dictionary containing the user profile information or error details.
    """
    try:
        result = get_authenticated_user(user_id=user_id)

        if result.get("status") != "success":
            return {
                "status": "error",
                "message": "Failed to retrieve authenticated user information.",
            }

        return {
            "status": "success",
            "message": "Authenticated user information retrieved successfully.",
            "user": result.get("user", {}),
        }

    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to retrieve authenticated user information: {str(e)}",
        }
