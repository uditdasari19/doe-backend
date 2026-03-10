from typing import Optional
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.gsuite.utils.gmail import send_mail


@tool
def send_mail_using_gmail(
    user_id: str,
    to: str,
    subject: str,
    body: str,
    config: RunnableConfig = None,
) -> dict:
    """
    Send an email using the user's Gmail account.

    Args:
        user_id (str): The user ID of the sender. Example: "user123"
        to (str): The email address of the recipient. Example: "recipient@example.com"
        subject (str): The subject of the email. Example: "Meeting Reminder"
        body (str): The body content of the email. Example: "Don't forget our meeting at 2 PM today."

    Returns:
        dict: A dictionary containing the status of the operation and either the message ID or an error message.
              Example: {"status": "success", "message_id": "16f89a23b8c9d0e7"}
    """
    print(
        f"Sending email to: {to} with subject: {subject} and body: {body} for user: {user_id}"
    )
    try:
        result = send_mail(user_id, to, subject, body)
        return {"status": "success", "message_id": result.get("id")}
    except Exception as e:
        return {"status": "error", "error": f"Failed to send email: {str(e)}"}
