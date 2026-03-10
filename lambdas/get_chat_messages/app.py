import json

from chat_utils import (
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
    query_params = event["params"].get("querystring", {})

    # Valid user credentials.
    if not validate_user_auth(user_id, session_id):
        return {
            "statusCode": 401,
            "body": json.dumps("Unauthorized access"),
        }
    chat_id = event["params"]["path"]["id"]
    if not chat_id:
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "Missing 'id' in request path"}),
        }

    # Extract pagination parameters
    limit = int(query_params.get("limit", 10))  # Default limit to 10 if not provided
    offset = int(query_params.get("offset", 0))  # Default offset to 0 if not provided

    chat_item = get_chat_item(chat_id)
    chat_texts = get_messages_by_chat_id(chat_id)
    chat_images = get_images_by_chat_id(chat_id)
    chat_videos = get_videos_by_chat_id(chat_id)
    chat_documents = get_docs_by_chat_id(chat_id)
    combined_chat_messages = chat_texts + chat_images + chat_videos + chat_documents
    sorted_chat_messages = sorted(combined_chat_messages, key=lambda x: x["timestamp"])

    # Apply pagination
    paginated_messages = sorted_chat_messages[offset : offset + limit]

    # Include chat_item and chat_messages in the response
    response_body = {"chat": chat_item, "messages": paginated_messages}

    return {
        "statusCode": 200,
        "body": json.dumps(response_body),
        "headers": {"Content-Type": "application/json"},
    }
