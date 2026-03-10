import boto3
import uuid
import time
import json
from typing import Optional, List

from globals.utils import get_connection_id, get_message_id


def wait_for_user_response(
    query_text: str,
    query_type: str,
    query_description: Optional[str] = None,
    choices: Optional[List[str]] = None,
    interrupt_id: Optional[str] = None,
) -> Optional[str]:
    """
    Creates an interrupt record in DynamoDB and waits for user response.

    Args:
        query_text (str): The text of the interrupt query
        query_type (str): Type of query - either 'text' or 'choice'
        query_description (Optional[str]): Additional description or context for the query
        choices (Optional[List[str]]): List of choices for choice type queries
        interrupt_id (Optional[str]): Custom interrupt ID, generates UUID if not provided
    Returns:
        Optional[str]: The user's response if received, None if timeout
    """
    dynamodb = boto3.resource("dynamodb")
    table = dynamodb.Table("UserInterrupts")
    gatewayapi = boto3.client(
        "apigatewaymanagementapi",
        endpoint_url="https://hovocj1eqg.execute-api.us-east-1.amazonaws.com/Dev",
    )

    if not interrupt_id:
        interrupt_id = str(uuid.uuid4())

    item = {
        "interrupt_id": interrupt_id,
        "query_text": query_text,
        "query_type": query_type,
        "query_description": query_description,
        "status": "pending_user_response",
    }

    if choices and query_type == "choice":
        item["choices"] = choices
    else:
        item["choices"] = None

    # Create the interrupt record
    table.put_item(Item=item)

    # Send interrupt to frontend
    gatewayapi.post_to_connection(
        ConnectionId=get_connection_id(),
        Data=json.dumps(
            {
                "message": item,
                "message_id": get_message_id(),
                "message_type": "interrupt",
            }
        ),
    )

    # Poll with exponential backoff
    wait_time = 0.5
    total_wait = 0
    max_wait = 60  # Maximum wait time in seconds

    while total_wait < max_wait:
        # Get latest record
        response = table.get_item(Key={"interrupt_id": interrupt_id})
        record = response.get("Item")

        if record and record["status"] == "completed":
            return record.get("user_response")

        time.sleep(wait_time)
        total_wait += wait_time
        wait_time = min(
            wait_time * 2, max_wait - total_wait
        )  # Double wait time but don't exceed remaining time

    return None


if __name__ == "__main__":
    # Example usage:
    text_interrupt = wait_for_user_response(
        query_text="What is your name?",
        query_type="text",
        connection_id="test-connection-id",
        query_description="Please provide your full name",
        message_id="test-message-id",
    )

    choice_interrupt = wait_for_user_response(
        query_text="What is your favorite color?",
        query_type="choice",
        connection_id="test-connection-id",
        query_description="Select your preferred color from the options below",
        choices=["Red", "Blue", "Green"],
        message_id="test-message-id",
    )
