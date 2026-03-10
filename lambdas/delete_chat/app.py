import json

from chat_utils import (
    create_new_chat,
    delete_chat_and_messages,
    get_chats,
    update_chat_title,
)
from auth_utils import validate_user_auth


def lambda_handler(event, context):

    print("event: ", event)
    # Extract headers from the event
    headers = event["params"]["header"]
    user_id = headers.get("user_id", "No User-Id header")
    session_id = headers.get("session_id", "No Session-Id header")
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
    success = delete_chat_and_messages(chat_id=chat_id)

    if success:
        return {
            "statusCode": 200,
            "body": json.dumps(
                {"message": "Chat and corresponding messages deleted successfully"}
            ),
        }
    else:
        return {
            "statusCode": 500,
            "body": json.dumps(
                {"error": "Failed to delete chat and corresponding messages"}
            ),
        }
