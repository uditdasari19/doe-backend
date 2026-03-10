from typing import List, Dict, Optional
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.gsuite.utils.google_sheets import list_google_sheets


@tool
def list_user_google_sheets(
    user_id: str, config: RunnableConfig = None
) -> List[Dict[str, str]]:
    """
    List all Google Sheets in the user's Google Drive. This tool retrieves all spreadsheets
    the user has access to, including those owned by the user and those shared with them.

    Args:
        user_id (str): The unique identifier for the user whose Google Sheets will be listed.
                      Example: "user123"

    Returns:
        list: A list of dictionaries, where each dictionary represents a Google Sheet with the following keys:
            - id (str): The unique identifier of the sheet. Example: "1abc...xyz"
            - name (str): The title/name of the sheet. Example: "Q1 Financial Report"
            - url (str): The direct URL to access the sheet. Example: "https://docs.google.com/spreadsheets/d/1abc...xyz"
            - createdTime (str): ISO timestamp of creation. Example: "2024-01-01T10:00:00.000Z"
            - modifiedTime (str): ISO timestamp of last modification. Example: "2024-01-15T14:30:00.000Z"

    Example:
        >>> result = list_user_google_sheets("user123")
        >>> print(result)
        [
            {
                "id": "1abc...xyz",
                "name": "Q1 Financial Report",
                "url": "https://docs.google.com/spreadsheets/d/1abc...xyz",
                "createdTime": "2024-01-01T10:00:00.000Z",
                "modifiedTime": "2024-01-15T14:30:00.000Z"
            },
            {
                "id": "2def...uvw",
                "name": "Team Project Timeline",
                "url": "https://docs.google.com/spreadsheets/d/2def...uvw",
                "createdTime": "2024-02-01T09:00:00.000Z",
                "modifiedTime": "2024-02-10T16:45:00.000Z"
            }
        ]
    """
    print(f"calling list_user_google_sheets tool with user_id: {user_id}")
    try:
        return list_google_sheets(user_id)
    except Exception as e:
        return [{"error": f"Failed to list sheets: {str(e)}"}]
