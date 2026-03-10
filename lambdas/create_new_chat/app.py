import json

from chat_utils import create_new_chat, get_chats
from auth_utils import validate_user_auth

from decimal_encoder import DecimalEncoder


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
    chat_title = event["body-json"]["title"]
    new_chat = create_new_chat(user_id=user_id, title=chat_title)
    if new_chat:
        return {"statusCode": 200, "body": json.dumps(new_chat)}
    else:
        return {"statusCode": 404, "body": json.dumps({"error": "Operation failed"})}
