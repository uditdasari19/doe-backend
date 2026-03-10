import boto3
import json


def lambda_handler(event, context):
    print("handleevent", event)
    print("handlecontext", context)
    connection_id = event["requestContext"]["connectionId"]
    body = json.loads(event["body"])

    lambda_client = boto3.client("lambda")
    lambda_client.invoke(
        FunctionName="generateUserResponse",  # Replace with your long-running Lambda function name
        InvocationType="Event",
        Payload=json.dumps({"connectionId": connection_id, "body": body}),
    )
    if "message_id" in body:
        message_id = body["message_id"]
    else:
        message_id = "unknown"

    return {
        "statusCode": 200,
        "body": json.dumps(f"Request acknowledged for message_id: {message_id}"),
    }
