from typing import Dict, Any
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.gsuite.utils.google_slides import search_google_slides


@tool
def search_user_google_slides(
    user_id: str, query: str, config: RunnableConfig = None
) -> Dict[str, Any]:
    """
    Search for Google Slides presentations in the user's drive that match a specific query.
    This tool performs a full-text search across all presentations the user has access to,
    including presentation names and content. The search is case-insensitive and supports
    partial matches.

    Args:
        user_id (str): The unique identifier for the user performing the search.
                      Example: "user123"
        query (str): The search term to find matching presentations. Can include partial words,
                    full phrases, or keywords.
                    Example: "quarterly review" or "business strategy" or "project update"

    Returns:
        dict: A dictionary containing search results and metadata:
            - query (str): The original search query
            - count (int): Number of presentations found
            - results (list): List of matching presentations, each containing:
                - id (str): Presentation ID
                - name (str): Presentation name
                - url (str): Direct access URL
                - createdTime (str): Creation timestamp
                - modifiedTime (str): Last modification timestamp

    Example:
        >>> result = search_user_google_slides("user123", "quarterly review")
        >>> print(result)
        {
            "query": "quarterly review",
            "count": 2,
            "results": [
                {
                    "id": "1abc...xyz",
                    "name": "Q1 2024 Review",
                    "url": "https://docs.google.com/presentation/d/1abc...xyz",
                    "createdTime": "2024-01-01T10:00:00.000Z",
                    "modifiedTime": "2024-01-15T14:30:00.000Z"
                },
                {
                    "id": "2def...uvw",
                    "name": "Q4 2023 Review",
                    "url": "https://docs.google.com/presentation/d/2def...uvw",
                    "createdTime": "2023-12-01T09:00:00.000Z",
                    "modifiedTime": "2023-12-15T16:45:00.000Z"
                }
            ]
        }
    """
    print(
        f"calling search_google_slides tool with user_id: {user_id} and query: {query}"
    )
    try:
        return search_google_slides(user_id, query)
    except Exception as e:
        return {"error": f"Failed to search presentations: {str(e)}"}
