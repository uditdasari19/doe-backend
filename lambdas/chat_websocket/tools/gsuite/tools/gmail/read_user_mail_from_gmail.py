from typing import Optional, Dict
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.gsuite.utils.gmail import read_specific_mail


@tool
def read_user_mail_from_gmail(
    user_id: str,
    mail_id: str,
    config: RunnableConfig = None,
) -> Dict[str, Optional[str]]:
    """
    Read a specific email from the user's Gmail account.

    Args:
        user_id (str): The user ID for whom the email will be read. Example: "user123"
        mail_id (str): The ID of the email to be read. Example: "16f89a23b8c9d0e7"

    Returns:
        dict: A dictionary containing the email details with the following keys:
            - subject (str, optional): The subject of the email. Example: "Important Meeting Tomorrow"
            - sender (str, optional): The sender of the email. Example: "john.doe@example.com"
            - body (str, optional): The body content of the email. Example: "Hello, This is to remind you about the important meeting scheduled for tomorrow at 10 AM."
            - error (str, optional): An error message if the operation failed. Example: "Failed to read email. Please reauthorize your Gmail account."

    Example:
        >>> result = read_user_mail_from_gmail("user123", "16f89a23b8c9d0e7")
        >>> print(result)
        {
            "subject": "Important Meeting Tomorrow",
            "sender": "john.doe@example.com",
            "body": "Hello, This is to remind you about the important meeting scheduled for tomorrow at 10 AM.",
            "error": None
        }
    """
    print(f"Reading email with ID: {mail_id} for user: {user_id}")
    try:
        mail_content = read_specific_mail(user_id, mail_id)
        return {
            "subject": mail_content.get("subject"),
            "sender": mail_content.get("from"),
            "body": mail_content.get("body"),
            "error": None,
        }
    except Exception as e:
        return {
            "subject": None,
            "sender": None,
            "body": None,
            "error": f"Failed to read email: {str(e)}",
        }
