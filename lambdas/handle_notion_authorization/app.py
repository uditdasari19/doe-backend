from urllib.parse import parse_qs
import boto3
import json
import requests
import base64

from auth_utils import set_notion_user_access_tokens

CLIENT_ID = "117d872b-594c-80e4-af28-003732ac6f1e"
CLIENT_SECRET = "secret_k9JRyHDTliKrDfJJPdIkzgJmmdOnfs2OkhSWutNoPX4"
HANDLE_NOTION_AUTHORIZATION_LAMBDA_URL = (
    "https://k5yvb7auw3smvgjeksvud5it3a0aasfj.lambda-url.us-east-1.on.aws/"
)


def lambda_handler(event, context):
    print("handleevent", event)
    print("handlecontext", context)

    code = extract_code_from_event(event)
    user_id = extract_user_id_from_event(event)
    exchange_code_for_tokens(code, user_id)

    return {
        "statusCode": 200,
        "body": json.dumps("hello notion"),
    }


def extract_code_from_event(event):
    raw_query_string = event.get("rawQueryString", "")
    query_params = parse_qs(raw_query_string)
    code = query_params.get("code", [None])[0]

    print("Code:", code)
    return code


def extract_user_id_from_event(event):
    raw_query_string = event.get("rawQueryString", "")
    query_params = parse_qs(raw_query_string)
    user_id = query_params.get("state", [None])[0]

    print("user_id:", user_id)
    return user_id


def exchange_code_for_tokens(code, user_id):
    token_url = "https://api.notion.com/v1/oauth/token"

    # Encode client credentials
    client_credentials = f"{CLIENT_ID}:{CLIENT_SECRET}"
    encoded_credentials = base64.b64encode(client_credentials.encode()).decode()

    headers = {
        "Authorization": f"Basic {encoded_credentials}",
        "Content-Type": "application/json",
    }
    payload = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": HANDLE_NOTION_AUTHORIZATION_LAMBDA_URL,
    }

    response = requests.post(token_url, headers=headers, json=payload)
    tokens = response.json()

    print("tokens: ", tokens)

    if "error" in tokens:
        print(f"Error: {tokens['error']}")
        return False

    access_token = tokens["access_token"]
    refresh_token = tokens.get("refresh_token")
    print("access_token: ", access_token, "refresh_token", refresh_token)

    set_notion_user_access_tokens(user_id, access_token, refresh_token)
    return True
