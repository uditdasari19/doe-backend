from urllib.parse import parse_qs
import boto3
import json
import requests

from auth_utils import set_github_user_access_tokens

CLIENT_ID = "Ov23liOnFQ6inuVyp9P5" 
CLIENT_SECRET = "310920e55c333734f26ae337aadf8cef1cd9ecc2" 
HANDLE_GITHUB_AUTHORIZATION_LAMBDA_URL = (
    "https://g67bjgxsnkwb3czkshx2ixlyie0fbqci.lambda-url.us-east-1.on.aws/"
)


def lambda_handler(event, context):
    print("handleevent", event)
    print("handlecontext", context)

    code = extract_code_from_event(event)
    user_id = extract_user_id_from_event(event)
    exchange_code_for_tokens(code, user_id)

    return {
        "statusCode": 200,
        "body": json.dumps("GitHub authorization successful"),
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
    token_url = "https://github.com/login/oauth/access_token"
    
    payload = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "code": code,
        "redirect_uri": HANDLE_GITHUB_AUTHORIZATION_LAMBDA_URL,
    }

    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
    }

    response = requests.post(token_url, headers=headers, json=payload)
    tokens = response.json()

    print("tokens: ", tokens)

    if "error" in tokens:
        print(f"Error: {tokens['error']}")
        return False

    access_token = tokens.get("access_token")
    if not access_token:
        print("No access token received")
        return False

    # Validate the token by making a test API call
    validate_response = requests.get(
        "https://api.github.com/user",
        headers={"Authorization": f"Bearer {access_token}"}
    )
    
    if validate_response.status_code != 200:
        print(f"Token validation failed: {validate_response.status_code}")
        return False

    # GitHub OAuth doesn't provide refresh tokens
    refresh_token = None
    print("access_token: ", access_token)

    set_github_user_access_tokens(user_id, access_token, refresh_token)
    return True
