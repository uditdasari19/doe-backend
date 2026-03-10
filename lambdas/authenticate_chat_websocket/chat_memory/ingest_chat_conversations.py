from zep_cloud.client import Zep
from zep_cloud.types import Message
from chat_memory.config import ZEP_CLOUD_KEY


def ingest_chat_message(session_id: str, chat_content: str, role: str, role_type: str):
    """
    This function can be used to ingest a single chat message into long term memory which
    can be retrieved later as memory artifacts (summaries, facts and chat messages).

    Anytime a conversation happens in Doe either by the user or the AI, the corresponding chat messages
    can be ingested using this function to support long term memory retrieval.

    Parameters:
        session_id (str): A unique identifier to identify the current session for the above user.
        chat_content (str): This represents the content of the message being ingested.
        role (str): The role of the sender of the message (e.g., "user", "assistant").
        role_type (str): The type of the role (e.g., "user", "system").
    """
    client = Zep(
        api_key=ZEP_CLOUD_KEY,
    )
    return client.memory.add(
        session_id=session_id,
        messages=[Message(content=chat_content, role=role, role_type=role_type)],
    )
