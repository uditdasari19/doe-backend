from urllib.parse import parse_qs
import boto3
import json
import requests

from auth_utils import set_slack_user_access_tokens

CLIENT_ID = "7347629467926.8587344303841"  
CLIENT_SECRET = "cb7c5b8590e9a2ad227c6f26f692babc" 
HANDLE_SLACK_AUTHORIZATION_LAMBDA_URL = (
    "https://cc7azrqa6wziza4kwtqaarmp2q0fbgxl.lambda-url.us-east-1.on.aws/" 
)


def lambda_handler(event, context):
    print("handleevent", event)
    print("handlecontext", context)

    code = extract_code_from_event(event)
    user_id = extract_user_id_from_event(event)
    exchange_code_for_tokens(code, user_id)

    return {
        "statusCode": 200,
        "body": json.dumps("Slack authorization successful"),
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
    token_url = "https://slack.com/api/oauth.v2.access"
    
    payload = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "code": code,
        "redirect_uri": HANDLE_SLACK_AUTHORIZATION_LAMBDA_URL,
    }

    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
    }

    response = requests.post(token_url, headers=headers, data=payload)
    tokens = response.json()

    print("tokens: ", tokens)

    if not tokens.get("ok"):
        print(f"Error: {tokens.get('error')}")
        return False

    access_token = tokens.get("access_token")
    if not access_token:
        print("No access token received")
        return False

    # Validate the token by making a test API call
    validate_response = requests.get(
        "https://slack.com/api/auth.test",
        headers={"Authorization": f"Bearer {access_token}"}
    )
    
    validate_data = validate_response.json()
    if not validate_data.get("ok"):
        print(f"Token validation failed: {validate_data.get('error')}")
        return False

    # Get refresh token if available (enterprise apps may provide it)
    refresh_token = tokens.get("refresh_token")
    print("access_token: ", access_token, "refresh_token:", refresh_token)

    set_slack_user_access_tokens(user_id, access_token, refresh_token)
    return True 