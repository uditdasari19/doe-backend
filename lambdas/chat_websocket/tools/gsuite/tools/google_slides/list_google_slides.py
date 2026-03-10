from typing import List, Dict, Optional
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.gsuite.utils.google_slides import list_google_slides


@tool
def list_user_google_slides(
    user_id: str, config: RunnableConfig = None
) -> List[Dict[str, str]]:
    """
    List all Google Slides presentations in the user's Google Drive. This tool retrieves all presentations
    the user has access to, including those owned by the user and those shared with them.

    Args:
        user_id (str): The unique identifier for the user whose Google Slides will be listed.
                      Example: "user123". This should be the same as user for whom chat session is initiated.

    Returns:
        list: A list of dictionaries, where each dictionary represents a presentation with the following keys:
            - id (str): The unique identifier of the presentation. Example: "1abc...xyz"
            - name (str): The title of the presentation. Example: "Company Overview 2024"
            - url (str): The direct URL to access the presentation. Example: "https://docs.google.com/presentation/d/1abc...xyz"
            - createdTime (str): ISO timestamp of creation. Example: "2024-01-01T10:00:00.000Z"
            - modifiedTime (str): ISO timestamp of last modification. Example: "2024-01-15T14:30:00.000Z"

    Example:
        >>> result = list_user_google_slides("user123")
        >>> print(result)
        [
            {
                "id": "1abc...xyz",
                "name": "Company Overview 2024",
                "url": "https://docs.google.com/presentation/d/1abc...xyz",
                "createdTime": "2024-01-01T10:00:00.000Z",
                "modifiedTime": "2024-01-15T14:30:00.000Z"
            }
        ]
    """
    print(f"calling list_user_google_slides tool with user_id: {user_id}")
    try:
        return list_google_slides(user_id)
    except Exception as e:
        return [{"error": f"Failed to list presentations: {str(e)}"}]
