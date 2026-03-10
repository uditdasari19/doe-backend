from typing import Dict, Optional, Union
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.github.utils.users import get_authenticated_user


@tool
def fetch_user_info_tool(
    user_id: str,
    config: RunnableConfig = None,
) -> Dict[str, Optional[Union[str, Dict[str, str]]]]:
    """
    Fetch the authenticated user's GitHub information.

    Args:
        user_id (str): The user ID for whom to fetch GitHub information. Example: "user123"

    Returns:
        dict: A dictionary containing the status of the operation and the user's information.
            - status (str): "success" or "error"
            - user_info (dict, optional): The user's information such as username, bio, etc.
            - error (str, optional): Error message in case of failure.
    """
    print(f"Fetching GitHub user information for user: {user_id}")
    try:
        result = get_authenticated_user(user_id)
        return {"status": "success", "user": result["user"]}
    except Exception as e:
        return {
            "status": "error",
            "error": f"Failed to fetch GitHub user information: {str(e)}",
        }
