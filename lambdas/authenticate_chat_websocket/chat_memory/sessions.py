import uuid

from zep_cloud.client import Zep
from chat_memory.config import ZEP_CLOUD_KEY


def create_chat_session(user_id: str, session_id: str) -> str:
    """
    This function creates a new chat session in long term memory for the given user and returns back a unique session id.

    Parameters:
        user_id (str): A unique identifier to identify the current user involved in this conversation.
        session_id (str): A unique session id for the newly created session.

    Returns:
        session_id (str): A unique session id for the newly created session.
    """
    client = Zep(
        api_key=ZEP_CLOUD_KEY,
    )

    # Create session associated with the given user.
    client.memory.add_session(session_id=session_id, user_id=user_id)
    return session_id
