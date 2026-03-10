import uuid
import boto3
from datetime import datetime, timezone

dynamodb = boto3.resource("dynamodb")

table_name = "users_images"
dynamodb_client = dynamodb.Table(table_name)


def get_image(file_name):
    response = dynamodb_client.query(
        IndexName="file_name-index",
        KeyConditionExpression=boto3.dynamodb.conditions.Key("file_name").eq(file_name),
    )

    return response.get("Items", [])[0]
