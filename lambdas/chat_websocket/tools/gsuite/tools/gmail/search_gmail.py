from typing import Optional, List, Dict, Union
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.gsuite.utils.gmail import search_gmail


@tool
def search_gmail_tool(
    user_id: str,
    query: str,
    config: RunnableConfig = None,
) -> Dict[str, Optional[Union[str, int, List[Dict[str, str]]]]]:
    """
    Search for emails in the user's Gmail account based on a query.

    Args:
        user_id (str): The user ID for whom to search Gmail. Example: "user123"
        query (str): The search query to filter emails. Example: "important meeting"

    Returns:
        dict: A dictionary containing the search results with the following keys:
            - status (str): The status of the search operation. Example: "success"
            - count (int, optional): The number of emails found. Example: 5
            - messages (list of dict, optional): List of email information matching the search query.
                Each dict contains 'id' and 'threadId'.
            - error (str, optional): An error message if the operation failed.
                Example: "Failed to search Gmail. Please reauthorize your account."
    """
    print(f"Searching for emails with query: {query} for user: {user_id}")
    try:
        result = search_gmail(user_id, query)
        # print(result)
        return {
            "status": "success",
            "count": result["count"],
            "messages": [
                {
                    "id": msg["id"],
                    "threadId": msg["threadId"],
                    "subject": msg["subject"],
                    "from": msg["from"],
                    "date": msg["date"],
                    "snippet": msg["snippet"],
                }
                for msg in result["results"]
            ],
        }
    except Exception as e:
        return {"status": "error", "error": f"Failed to search Gmail: {str(e)}"}


# print(search_gmail_tool("jordan", "krazimo"))
