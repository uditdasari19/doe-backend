import json
from auth_utils import validate_user_auth
from chat_utils import get_chat_item
from chat_memory.ingest_chat_conversations import ingest_chat_message
from chat_memory.get_or_create_user import get_or_create_user
from message_utils import add_message, get_messages
from chat_memory.sessions import create_chat_session
import boto3

# Initialize DynamoDB client
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table("WebSocketConnections")


def lambda_handler(event, context):
    print(event, context)
    connection_id = event["requestContext"]["connectionId"]
    # Extract headers and query parameters from the event
    headers = event.get("headers", {})
    queryStringParameters = event.get("queryStringParameters", {})

    # Get user_id and session_id from headers or query parameters
    user_id = headers.get("user_id") or queryStringParameters.get("user_id", "")
    session_creds = headers.get("session_id") or queryStringParameters.get(
        "session_id", ""
    )

    chat_id = queryStringParameters.get("chat_id")
    get_or_create_user(user_id)

    print(chat_id)

    if validate_user_auth(user_id, session_creds):
        # Authentication successful

        chat = get_chat_item(chat_id)
        print("Chat retrieved: ", chat)

        messages = get_messages(chat_id)

        if chat:
            if not messages:
                # Create a Zep session and add initial messages to initiate fact ingestion.
                user_message = "Hello!"
                user_message_item = add_message(
                    chat_id=chat_id, content=user_message, role="User"
                )
                assistant_message = "Hello!"
                assistant_message_item = add_message(
                    chat_id=chat_id, content=assistant_message, role="Assistant"
                )

                messages = messages + [user_message_item, assistant_message_item]

                # Add messages to Zep by creating a new session
                print("creating a new session with id: ", chat_id)
                session_id = create_chat_session(user_id, chat_id)

                # Ingest the user message.
                response = ingest_chat_message(
                    session_id=session_id,
                    chat_content=user_message,
                    role="user",
                    role_type="user",
                )
                # Ingest chat bot reply.
                response = ingest_chat_message(
                    session_id=session_id,
                    chat_content=assistant_message,
                    role="system",
                    role_type="assistant",
                )
            table.put_item(
                Item={
                    "connectionId": connection_id,
                    "session_creds": session_creds,
                    "user_id": user_id,
                    "chat": chat,
                    "messages": messages,
                }
            )

            response = {
                "statusCode": 200,
                "body": json.dumps(
                    {
                        "message": "Connected successfully",
                        "connection_id": connection_id,
                    }
                ),
            }
        else:
            response = {
                "statusCode": 400,
                "body": json.dumps({"message": "Chat not found."}),
            }

    else:
        # Authentication failed
        response = {
            "statusCode": 401,
            "body": json.dumps({"message": "Authentication failed"}),
        }

    return response
