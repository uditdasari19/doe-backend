import uuid
import boto3
from botocore.exceptions import ClientError
from datetime import datetime, timezone

dynamodb = boto3.resource("dynamodb")

table_name = "WebSocketConnections"
dynamodb_client = dynamodb.Table(table_name)


def get_metadata(connection_id):
    # Fetch the number of items from the table
    count_response = dynamodb_client.scan(Select="COUNT")
    item_count = count_response["Count"]
    # print(f"Total number of items in the table: {item_count}")

    # print(f"Attempting to get metadata for connection_id: {connection_id}")
    response = dynamodb_client.get_item(Key={"connectionId": connection_id})
    metadata = response.get("Item", {})
    # print(f"Retrieved metadata: {metadata}")

    # Add the item count to the metadata
    metadata["total_items"] = item_count

    return metadata


def add_message_to_metadata(connection_id, message):
    try:
        response = dynamodb_client.update_item(
            Key={"connectionId": connection_id},
            UpdateExpression="SET messages = list_append(messages, :new_message)",
            ExpressionAttributeValues={":new_message": [message]},
        )
    except ClientError as e:
        print(e.response["Error"]["Message"])
    return message
