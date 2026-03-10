import json
import boto3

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

    # Get interrupt_id and user_response from request body
    body = event["body-json"]
    interrupt_id = body.get("interrupt_id")
    user_response = body.get("user_response")

    if not interrupt_id or not user_response:
        return {
            "statusCode": 400,
            "body": json.dumps("Missing interrupt_id or user_response"),
        }

    # Get the interrupt record from DynamoDB
    dynamodb = boto3.resource("dynamodb")
    table = dynamodb.Table("UserInterrupts")

    interrupt_record = table.get_item(Key={"interrupt_id": interrupt_id}).get("Item")

    if not interrupt_record:
        return {
            "statusCode": 404,
            "body": json.dumps("Interrupt record not found"),
        }

    # Validate choice response if query_type is 'choice'
    if interrupt_record["query_type"] == "choice":
        if user_response not in interrupt_record["choices"]:
            return {
                "statusCode": 400,
                "body": json.dumps("Invalid choice selected"),
            }

    # Update the interrupt record with the response
    table.update_item(
        Key={"interrupt_id": interrupt_id},
        UpdateExpression="SET #status = :status, #user_response = :user_response",
        ExpressionAttributeNames={
            "#status": "status",
            "#user_response": "user_response",
        },
        ExpressionAttributeValues={
            ":status": "completed",
            ":user_response": user_response,
        },
    )

    return {
        "statusCode": 200,
        "body": json.dumps(
            {
                "message": "Response submitted successfully",
                "interrupt_id": interrupt_id,
            },
            cls=DecimalEncoder,
        ),
    }
