from typing import Optional
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.gsuite.utils.gsuite_docs import create_new_google_doc


@tool
def create_new_google_doc_tool(
    user_id: str,
    title: str,
    content: Optional[str] = "",
    config: RunnableConfig = None,
) -> dict:
    """
    Create a new Google Doc for the user with the specified title and optional content.

    Args:
        user_id (str): The user ID for whom to create a new Google Doc. Example: "user123"
        title (str): The title of the new Google Doc. Example: "Project Proposal"
        content (Optional[str]): The initial content of the Google Doc. Example: "This is the first draft of our project proposal."

    Returns:
        dict: A dictionary containing the status of the operation and either the document details or an error message.
              Example: {
                  "status": "success",
                  "documentId": "1ABC123def456GHI789",
                  "title": "Project Proposal",
                  "url": "https://docs.google.com/document/d/1ABC123def456GHI789/edit"
              }
    """
    print(f"Creating new Google Doc with title: {title} for user: {user_id}")
    try:
        result = create_new_google_doc(user_id, title, content)
        return {
            "status": "success",
            "documentId": result.get("documentId"),
            "title": result.get("title"),
            "url": result.get("url"),
        }
    except Exception as e:
        return {
            "status": "error",
            "error": f"Failed to create new Google Doc: {str(e)}",
        }
