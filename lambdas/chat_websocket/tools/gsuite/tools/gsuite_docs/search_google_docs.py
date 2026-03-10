from typing import Optional, List, Dict, Union
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig 
from tools.gsuite.utils.gsuite_docs import search_google_docs


@tool
def search_google_docs_tool(
    user_id: str,
    query: str,
    config: RunnableConfig = None,
) -> Dict[str, Optional[Union[str, List[Dict[str, str]]]]]:
    """
    Search for Google Docs based on a query for the specified user.

    Args:
        user_id (str): The user ID for whom to search Google Docs.
        query (str): The search query to filter Google Docs.

    Returns:
        Dict[str, Optional[Union[str, List[Dict[str, str]]]]]: A dictionary containing the search results.

    Example:
        >>> result = search_google_docs_tool("user123", "project proposal")
        >>> print(result)
        {
            'status': 'success',
            'documents': [
                {'id': 'doc1', 'name': 'Project Proposal 2023'},
                {'id': 'doc2', 'name': 'Draft Proposal'}
            ]
        }
    """
    print(f"Searching for Google Docs with query: {query} for user: {user_id}")
    try:
        result = search_google_docs(user_id, query)
        return {
            "status": "success",
            "documents": [{"id": doc["id"], "name": doc["name"]} for doc in result],
        }
    except Exception as e:
        return {
            "status": "error",
            "error": f"Failed to search Google Docs: {str(e)}",
            "documents": None,
        }
