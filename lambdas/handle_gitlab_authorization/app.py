from urllib.parse import parse_qs
import boto3
import json
import requests

from auth_utils import set_gitlab_user_access_tokens

CLIENT_ID = "0c4d78e27be22accddaf018251b52f64f95ea3e67c238236d40274a099892ff3"  # Replace with actual GitLab App client ID
CLIENT_SECRET = "gloas-4ebd953cfc09f4967f5193a1dc9a840cd7a67a5f53ef4d81fceb3c672af05561"  # Replace with actual GitLab App client secret
HANDLE_GITLAB_AUTHORIZATION_LAMBDA_URL = (
    "https://pmrscffxz565r4d2h2j3hnh5gm0giuex.lambda-url.us-east-1.on.aws/"
)


def lambda_handler(event, context):
    print("handleevent", event)
    print("handlecontext", context)

    code = extract_code_from_event(event)
    user_id = extract_user_id_from_event(event)
    exchange_code_for_tokens(code, user_id)

    return {
        "statusCode": 200,
        "body": json.dumps("GitLab authorization successful"),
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
    token_url = "https://gitlab.com/oauth/token"
    
    payload = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "code": code,
        "grant_type": "authorization_code",
        "redirect_uri": HANDLE_GITLAB_AUTHORIZATION_LAMBDA_URL,
    }

    headers = {
        "Content-Type": "application/json",
    }

    response = requests.post(token_url, headers=headers, json=payload)
    tokens = response.json()

    print("tokens: ", tokens)

    if "error" in tokens:
        print(f"Error: {tokens.get('error_description', tokens.get('error'))}")
        return False

    access_token = tokens.get("access_token")
    if not access_token:
        print("No access token received")
        return False

    # Validate the token by making a test API call
    validate_response = requests.get(
        "https://gitlab.com/api/v4/user",
        headers={"Authorization": f"Bearer {access_token}"}
    )
    
    if validate_response.status_code != 200:
        print(f"Token validation failed: {validate_response.status_code}")
        return False

    # GitLab provides a refresh token
    refresh_token = tokens.get("refresh_token")
    print("access_token: ", access_token, "refresh_token:", refresh_token)

    set_gitlab_user_access_tokens(user_id, access_token, refresh_token)
    return True 