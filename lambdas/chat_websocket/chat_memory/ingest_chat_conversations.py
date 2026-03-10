from zep_cloud.client import Zep
from zep_cloud.types import Message
from chat_memory.config import ZEP_CLOUD_KEY


def split_message(chat_content: str, role: str, role_type: str) -> list[Message]:
    """
    Split a message into chunks of 2500 characters or less.

    Parameters:
        chat_content (str): The content of the message to be split.
        role (str): The role of the sender of the message.
        role_type (str): The type of the role.

    Returns:
        list[Message]: A list of Message objects, each containing a chunk of the original content.
    """
    messages = []
    while len(chat_content) > 2500:
        split_index = chat_content[:2500].rfind(".")
        if split_index == -1:  # If no period found, force split at 2500
            split_index = 2500

        messages.append(
            Message(
                content=chat_content[: split_index + 1].strip(),
                role=role,
                role_type=role_type,
            )
        )
        chat_content = chat_content[split_index + 1 :].strip()

    # Add any remaining content as the last message
    if chat_content:
        messages.append(Message(content=chat_content, role=role, role_type=role_type))

    return messages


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

    # Split the message if it exceeds 2500 characters
    messages = split_message(chat_content, role, role_type)

    # Ingest all messages
    return client.memory.add(
        session_id=session_id,
        messages=messages,
    )