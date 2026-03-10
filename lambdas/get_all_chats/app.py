import json

from chat_utils  import (
    get_chat_item,
    get_chats,
    get_docs_by_chat_id,
    get_images_by_chat_id,
    get_messages_by_chat_id,
    get_videos_by_chat_id,
)
from auth_utils import validate_user_auth


def lambda_handler(event, context):

    print("event: ", event)
    # Extract headers from the event
    headers = event["params"]["header"]
    user_id = headers.get("user_id", "No User-Id header")
    session_id = headers.get("session_id", "No Session-Id header")
    # Validate user credentials.
    if not validate_user_auth(user_id, session_id):
        return {
            "statusCode": 401,
            "body": json.dumps("Unauthorized access"),
        }
    chats = get_chats(user_id)

    for chat in chats:
        chat_id = chat["id"]
        no_of_messages = messagecounter(chat_id)  # Call untitled with the 'id'
        chat["no_of_messages"] = no_of_messages  # Add the result to the dictionary

    return {"statusCode": 200, "body": json.dumps(chats)}

def messagecounter(chat_id):
    chat_texts = get_messages_by_chat_id(chat_id)
    chat_images = get_images_by_chat_id(chat_id)
    chat_videos = get_videos_by_chat_id(chat_id)
    chat_documents = get_docs_by_chat_id(chat_id)
    combined_chat_messages = chat_texts + chat_images + chat_videos + chat_documents
    return len(combined_chat_messages)