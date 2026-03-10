import base64
import boto3
import json

from auth_utils import validate_user_auth
from document_utils import create_new_document, upload_blob_to_s3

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
    chat_id = event["params"]["querystring"]["id"]
    if not chat_id:
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "Missing 'id' in request path"}),
        }

    file_name = event["params"]["querystring"]["file_name"]
    file_blob = event["body-json"]["file_bytes"]
    file_ext = event["body-json"]["file_ext"]

    upload_blob_to_s3(file_name, base64.b64decode(file_blob))

    # Add a document record for this item in Dynamodb table
    create_new_document(chat_id, file_name)

    lambda_client = boto3.client("lambda")
    lambda_client.invoke(
        FunctionName="uploadDocuments",
        InvocationType="Event",
        Payload=json.dumps(
            {"user_id": user_id, "file_ext": file_ext, "file_name": file_name}
        ),
    )

    return {
        "statusCode": 200,
        "body": json.dumps(f"Upload started..."),
    }
