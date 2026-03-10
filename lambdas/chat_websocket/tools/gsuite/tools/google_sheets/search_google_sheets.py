from typing import Dict, Any
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.gsuite.utils.google_sheets import search_google_sheets


@tool
def search_user_google_sheets(
    user_id: str, query: str, config: RunnableConfig = None
) -> Dict[str, Any]:
    """
    Search for Google Sheets in the user's drive that match a specific query. This tool performs
    a full-text search across all Google Sheets the user has access to, including sheet names
    and content. The search is case-insensitive and supports partial matches.

    Args:
        user_id (str): The unique identifier for the user performing the search.
                      Example: "user123"
        query (str): The search term to find matching sheets. Can include partial words,
                    full phrases, or keywords.
                    Example: "budget 2024" or "sales report" or "project timeline"

    Returns:
        dict: A dictionary containing search results and metadata:
            - query (str): The original search query
            - count (int): Number of sheets found
            - results (list): List of matching sheets, each containing:
                - id (str): Sheet ID
                - name (str): Sheet name
                - url (str): Direct access URL
                - createdTime (str): Creation timestamp
                - modifiedTime (str): Last modification timestamp

    Example:
        >>> result = search_user_google_sheets("user123", "budget 2024")
        >>> print(result)
        {
            "query": "budget 2024",
            "count": 2,
            "results": [
                {
                    "id": "1abc...xyz",
                    "name": "2024 Annual Budget",
                    "url": "https://docs.google.com/spreadsheets/d/1abc...xyz",
                    "createdTime": "2024-01-01T10:00:00.000Z",
                    "modifiedTime": "2024-01-15T14:30:00.000Z"
                },
                {
                    "id": "2def...uvw",
                    "name": "Department Budget 2024",
                    "url": "https://docs.google.com/spreadsheets/d/2def...uvw",
                    "createdTime": "2024-01-05T09:00:00.000Z",
                    "modifiedTime": "2024-01-10T16:45:00.000Z"
                }
            ]
        }
    """
    print(
        f"calling search_user_google_sheets tool with user_id: {user_id} and query: {query}"
    )
    try:
        return search_google_sheets(user_id, query)
    except Exception as e:
        return {"error": f"Failed to search sheets: {str(e)}"}
