from typing import Optional, Dict
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.gsuite.utils.gsuite_docs import fetch_google_doc_info


@tool
def fetch_google_doc_info_tool(
    user_id: str,
    doc_id: str,
    content_focus: str,
    config: RunnableConfig = None,
) -> Dict[str, Optional[str]]:
    """
    Fetch information about a specific Google Doc for the user.

    Args:
        user_id (str): The user ID for whom to fetch the Google Doc info.
            Example: "user123"
        doc_id (str): The ID of the Google Doc to fetch.
            Example: "1ABC123def456GHI789"
        content_focus (str): IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field

    Returns:
        Dict[str, Optional[str]]: A dictionary containing the following keys:
            - status (str): The status of the fetch operation.
                Example: "success" or "error"
            - title (Optional[str]): The title of the Google Doc.
                Example: "Project Proposal"
            - documentId (Optional[str]): The ID of the Google Doc.
                Example: "1ABC123def456GHI789"
            - revisionId (Optional[str]): The revision ID of the Google Doc.
                Example: "ALm37BUxxx"
            - content (Optional[str]): The content of the Google Doc.
                Example: "This is the content of the document..."
            - error (Optional[str]): An error message if the operation failed.
                Example: "Failed to fetch Google Doc info. Please reauthorize your account."
    """
    print(f"Fetching Google Doc info for user: {user_id} with doc_id: {doc_id}")
    try:
        result = fetch_google_doc_info(user_id, doc_id)
        return {"status": "success", **result}
    except Exception as e:
        return {
            "status": "error",
            "error": f"Failed to fetch Google Doc info: {str(e)}",
        }
