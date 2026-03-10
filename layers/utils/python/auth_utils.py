import boto3
from botocore.exceptions import ClientError

dynamodb = boto3.resource("dynamodb")

table_name = "Users"
dynamodb_client = dynamodb.Table(table_name)


def validate_user_auth(user_id, session_id):
    print("params: ", user_id, session_id)
    # Skip authentication for guest users.
    if user_id.startswith("guest_"):
        return True
    item = dynamodb_client.get_item(Key={"id": user_id}).get("Item", {})
    print(item)
    return item.get("session_id", "") == session_id


def initialize_third_party_integrations(user_id):
    try:
        # Step 1: Initialize third_party_integrations if it doesn't exist
        response = dynamodb_client.update_item(
            Key={"id": user_id},
            UpdateExpression="SET third_party_integrations = if_not_exists(third_party_integrations, :empty_map)",
            ExpressionAttributeValues={
                ":empty_map": {}  # Initialize third_party_integrations as an empty map if it doesn't exist
            },
            ReturnValues="UPDATED_NEW",
        )
        return response
    except ClientError as e:
        print(f"Failed to initialize third_party_integrations: {e}")
        return None


def set_spotify_user_access_tokens(user_id, access_token, refresh_token):
    try:
        initialize_third_party_integrations(user_id)
        # Step 2: Update Spotify credentials under third_party_integrations
        response = dynamodb_client.update_item(
            Key={"id": user_id},
            UpdateExpression="SET third_party_integrations.spotify = :spotify_creds",
            ExpressionAttributeValues={
                ":spotify_creds": {
                    "access_token": access_token,
                    "refresh_token": refresh_token,
                }
            },
            ReturnValues="UPDATED_NEW",
        )
        return response
    except ClientError as e:
        print(f"Failed to update Spotify credentials: {e}")
        return None


def set_notion_user_access_tokens(user_id, access_token, refresh_token):
    try:
        initialize_third_party_integrations(user_id)
        # Update Notion credentials under third_party_integrations
        response = dynamodb_client.update_item(
            Key={"id": user_id},
            UpdateExpression="SET third_party_integrations.notion = :notion_creds",
            ExpressionAttributeValues={
                ":notion_creds": {
                    "access_token": access_token,
                    "refresh_token": refresh_token,
                }
            },
            ReturnValues="UPDATED_NEW",
        )
        return response
    except ClientError as e:
        print(f"Failed to update Notion credentials: {e}")
        return None


def set_miro_user_access_token(user_id, access_token):
    try:
        initialize_third_party_integrations(user_id)
        # Update Miro credentials under third_party_integrations
        response = dynamodb_client.update_item(
            Key={"id": user_id},
            UpdateExpression="SET third_party_integrations.miro = :miro_creds",
            ExpressionAttributeValues={
                ":miro_creds": {
                    "access_token": access_token,
                }
            },
            ReturnValues="UPDATED_NEW",
        )
        return response
    except ClientError as e:
        print(f"Failed to update Miro credentials: {e}")
        return None


def set_gsuite_user_access_tokens(user_id, access_token, refresh_token):
    try:
        initialize_third_party_integrations(user_id)
        # Update GSuite credentials under third_party_integrations
        response = dynamodb_client.update_item(
            Key={"id": user_id},
            UpdateExpression="SET third_party_integrations.gsuite = :gsuite_creds",
            ExpressionAttributeValues={
                ":gsuite_creds": {
                    "access_token": access_token,
                    "refresh_token": refresh_token,
                }
            },
            ReturnValues="UPDATED_NEW",
        )
        return response
    except ClientError as e:
        print(f"Failed to update GSuite credentials: {e}")
        return None


def set_github_user_access_tokens(user_id, access_token, refresh_token=None):
    try:
        initialize_third_party_integrations(user_id)
        # Update GitHub credentials under third_party_integrations
        response = dynamodb_client.update_item(
            Key={"id": user_id},
            UpdateExpression="SET third_party_integrations.github = :github_creds",
            ExpressionAttributeValues={
                ":github_creds": {
                    "access_token": access_token,
                    "refresh_token": refresh_token,
                }
            },
            ReturnValues="UPDATED_NEW",
        )
        return response
    except ClientError as e:
        print(f"Failed to update GitHub credentials: {e}")
        return None


def set_slack_user_access_tokens(user_id, access_token, refresh_token=None):
    try:
        initialize_third_party_integrations(user_id)
        # Update Slack credentials under third_party_integrations
        response = dynamodb_client.update_item(
            Key={"id": user_id},
            UpdateExpression="SET third_party_integrations.slack = :slack_creds",
            ExpressionAttributeValues={
                ":slack_creds": {
                    "access_token": access_token,
                    "refresh_token": refresh_token,
                }
            },
            ReturnValues="UPDATED_NEW",
        )
        return response
    except ClientError as e:
        print(f"Failed to update Slack credentials: {e}")
        return None


def set_gitlab_user_access_tokens(user_id, access_token, refresh_token=None):
    try:
        initialize_third_party_integrations(user_id)
        # Update GitLab credentials under third_party_integrations
        response = dynamodb_client.update_item(
            Key={"id": user_id},
            UpdateExpression="SET third_party_integrations.gitlab = :gitlab_creds",
            ExpressionAttributeValues={
                ":gitlab_creds": {
                    "access_token": access_token,
                    "refresh_token": refresh_token,
                }
            },
            ReturnValues="UPDATED_NEW",
        )
        return response
    except ClientError as e:
        print(f"Failed to update GitLab credentials: {e}")
        return None


def fetch_third_party_credentials(user_id, app_name):
    try:
        # Fetch the user record from DynamoDB
        response = dynamodb_client.get_item(Key={"id": user_id})
        user_data = response.get("Item")

        if not user_data:
            return f"User with id {user_id} not found."

        # Fetch the third-party credentials for the specified app
        third_party_integrations = user_data.get("third_party_integrations", {})
        app_credentials = third_party_integrations.get(app_name)

        if app_credentials:
            return app_credentials
        else:
            return f"No credentials found for {app_name}."

    except ClientError as e:
        print(f"Failed to fetch credentials: {e}")
        return None
