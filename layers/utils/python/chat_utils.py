import uuid
import boto3
import urllib
from botocore.exceptions import ClientError
from datetime import datetime, timezone

dynamodb = boto3.resource("dynamodb")

chats_table_name = "Chat"
chats_dynamodb_client = dynamodb.Table(chats_table_name)

messages_table_name = "Message"
messages_dynamodb_client = dynamodb.Table(messages_table_name)

images_table_name = "users_images"
images_dynamodb_client = dynamodb.Table(images_table_name)

videos_table_name = "users_videos"
videos_dynamodb_client = dynamodb.Table(videos_table_name)

docs_table_name = "Document"
docs_dynamodb_client = dynamodb.Table(docs_table_name)


def get_chats(user_id):
    response = chats_dynamodb_client.query(
        IndexName="user_id-index",
        KeyConditionExpression=boto3.dynamodb.conditions.Key("user_id").eq(user_id),
    )
    return response.get("Items", [])


def get_chat_item(chat_id):
    try:
        response = chats_dynamodb_client.get_item(Key={"id": chat_id})
        return response.get("Item")  # Returns None if 'Item' key is not found
    except ClientError as e:
        print(f"Error retrieving item: {e}")
        return None


def create_new_chat(user_id, title):
    # Get the current time in ISO 8601 format with UTC timezone
    current_time = datetime.now(timezone.utc).isoformat()
    # Generate a unique identifier for Id
    chat_id = uuid.uuid4()
    print("chatid: ", chat_id)
    # Define the new chat item
    new_chat_item = {
        "id": str(chat_id),
        "created_at": str(current_time),
        "title": str(title),
        "user_id": str(user_id),
    }
    # Put the item into the table
    try:
        response = chats_dynamodb_client.put_item(Item=new_chat_item)
        return new_chat_item
    except ClientError as e:
        print(e.response["Error"]["Message"])


def update_chat_title(chat_id, new_title):
    """
    Update the title of an existing chat item.

    :param chat_id: The ID of the chat to update.
    :param new_title: The new title for the chat.
    :return: The updated chat item if successful, otherwise None.
    """
    try:
        # Get the current item
        response = chats_dynamodb_client.get_item(Key={"id": chat_id})
        if "Item" not in response:
            print(f"Chat with ID {chat_id} not found.")
            return None

        # Extract existing item attributes
        chat_item = response["Item"]
        created_at = chat_item.get("created_at")
        user_id = chat_item.get("user_id")

        # Update only the title
        updated_chat_item = {
            "id": chat_id,
            "created_at": created_at,  # Keep existing value
            "title": new_title,
            "user_id": user_id,  # Keep existing value
        }
        print("updating chat item...")
        # Put the updated item into the table
        response = chats_dynamodb_client.put_item(Item=updated_chat_item)
        return updated_chat_item
    except ClientError as e:
        print(e.response["Error"]["Message"])
        return None


def get_messages_by_chat_id(chat_id):
    """
    Retrieve all messages from DynamoDB for a given chat ID.

    :param chat_id: The ID of the chat to retrieve messages for.
    :return: List of messages if found, otherwise an empty list.
    """
    try:
        # Perform the query operation
        response = messages_dynamodb_client.query(
            KeyConditionExpression=boto3.dynamodb.conditions.Key("chat_id").eq(chat_id)
        )
        items = response.get(
            "Items", []
        )  # Return the list of items, or an empty list if no items found
        text_messages = [
            {
                "message_type": "text",
                "role": item["role"],
                "content": item["content"],
                "timestamp": item["created_at"],
            }
            for item in items
        ]
        return text_messages
    except ClientError as e:
        print(f"Error retrieving items: {e}")
        return []


def get_s3_url(bucket_name, folder_name, file_name):
    # URL-encode the folder and file names
    encoded_folder_name = urllib.parse.quote(folder_name)
    encoded_file_name = urllib.parse.quote(file_name)

    s3_url = f"https://{bucket_name}.s3.amazonaws.com/{encoded_folder_name}/{encoded_file_name}"
    return s3_url


def get_images_by_chat_id(chat_id):
    """
    Retrieve all images from DynamoDB for a given chat ID.

    :param chat_id: The ID of the chat to retrieve messages for.
    :return: List of image metadata if found, otherwise an empty list.
    """
    try:
        response = images_dynamodb_client.query(
            IndexName="chat_id-timestamp-index",
            KeyConditionExpression=boto3.dynamodb.conditions.Key("chat_id").eq(chat_id),
        )
        items = response.get(
            "Items", []
        )  # Return the list of items, or an empty list if no items found
        image_messages = [
            {
                "message_type": "image",
                "role": "user",
                "image_url": get_s3_url(
                    item["bucket_name"],
                    item["folder_name"],
                    item["file_name"],
                ),
                "timestamp": item["timestamp"],
            }
            for item in items
        ]
        return image_messages
    except ClientError as e:
        print(f"Error retrieving items: {e}")
        return []


def get_videos_by_chat_id(chat_id):
    """
    Retrieve all videos from DynamoDB for a given chat ID.

    :param chat_id: The ID of the chat to retrieve messages for.
    :return: List of video metadata if found, otherwise an empty list.
    """
    try:
        response = videos_dynamodb_client.query(
            IndexName="chat_id-timestamp-index",
            KeyConditionExpression=boto3.dynamodb.conditions.Key("chat_id").eq(chat_id),
        )
        items = response.get(
            "Items", []
        )  # Return the list of items, or an empty list if no items found
        video_messages = [
            {
                "message_type": "video",
                "role": "user",
                "video_url": get_s3_url(
                    item["bucket_name"],
                    item["folder_name"],
                    item["file_name"],
                ),
                "timestamp": item["timestamp"],
                **({"live": item["live"]} if "live" in item else {"live":False}),
            }
            for item in items
        ]
        return video_messages
    except ClientError as e:
        print(f"Error retrieving items: {e}")
        return []


def get_docs_by_chat_id(chat_id):
    """
    Retrieve all docs from DynamoDB for a given chat ID.

    :param chat_id: The ID of the chat to retrieve messages for.
    :return: List of document metadata if found, otherwise an empty list.
    """
    try:
        # Perform the query operation
        response = docs_dynamodb_client.query(
            KeyConditionExpression=boto3.dynamodb.conditions.Key("chat_id").eq(chat_id)
        )
        items = response.get(
            "Items", []
        )  # Return the list of items, or an empty list if no items found
        print("item: ", items)
        doc_messages = [
            {
                "message_type": "document",
                "role": "user",
                "doc_url": get_s3_url(
                    item["bucket_name"],
                    item["folder_name"],
                    item["file_name"],
                ),
                "timestamp": item["timestamp"],
            }
            for item in items
        ]
        return doc_messages
    except ClientError as e:
        print(f"Error retrieving items: {e}")
        return []


def delete_chat_and_messages(chat_id):
    """
    Delete a chat item and its corresponding messages.

    :param chat_id: The ID of the chat to delete.
    :return: True if the deletion was successful, otherwise False.
    """
    try:
        # Delete the chat item
        chats_dynamodb_client.delete_item(Key={"id": chat_id})
        print(f"Chat with ID {chat_id} deleted successfully.")

        # Get messages corresponding to the chat_id
        response = messages_dynamodb_client.query(
            KeyConditionExpression=boto3.dynamodb.conditions.Key("chat_id").eq(chat_id)
        )

        messages = response.get("Items", [])

        # Delete each message
        with messages_dynamodb_client.batch_writer() as batch:
            for message in messages:
                batch.delete_item(Key={"chat_id": chat_id, "id": message["id"]})
                print(
                    f"Message with ID {message['id']} for chat {chat_id} deleted successfully."
                )

        return True
    except ClientError as e:
        print("Deletion Failed:")
        print(e.response["Error"]["Message"])
        return False
