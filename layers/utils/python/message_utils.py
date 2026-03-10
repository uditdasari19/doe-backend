import uuid
import boto3
from botocore.exceptions import ClientError
from datetime import datetime, timezone

dynamodb = boto3.resource("dynamodb")

table_name = "Message"
dynamodb_client = dynamodb.Table(table_name)


def get_messages(chat_id):
    response = dynamodb_client.query(
        IndexName="chat_id-index",
        KeyConditionExpression=boto3.dynamodb.conditions.Key("chat_id").eq(chat_id),
    )

    return response.get("Items", [])


def add_message(chat_id, content, role, message_id=None):
    # Get the current time in ISO 8601 format with UTC timezone
    current_time = datetime.now(timezone.utc).isoformat()
    id = message_id
    if id is None:
        # Generate a unique identifier for Id
        id = uuid.uuid4()
    # Define the new item
    item = {
        "id": str(id),
        "chat_id": chat_id,
        "created_at": str(current_time),
        "content": content,
        "role": role,
    }
    # Put the item into the table
    try:
        response = dynamodb_client.put_item(Item=item)
    except ClientError as e:
        print(e.response["Error"]["Message"])
    return item
