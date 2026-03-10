from urllib.parse import parse_qs, urlparse
import boto3
import json
import requests

from auth_utils import set_spotify_user_access_tokens

CLIENT_ID = "35c96878495a414992ffdfb5881d4106"
CLIENT_SECRET = "1ab9a102d42c430c8b7a319fa52aa180"
HANDLE_SPOTIFY_AUTHORIZATION_LAMBDA_URL = (
    "https://iqydg7wwbkbnxydfr6jop2z5i40wttja.lambda-url.us-east-1.on.aws/"
)


def lambda_handler(event, context):
    print("handleevent", event)
    print("handlecontext", context)

    code = extract_code_from_event(event)
    user_id = extract_user_id_from_event(event)
    exchange_code_for_tokens(code, user_id)

    return {
        "statusCode": 200,
        "body": json.dumps(f"hello spotify"),
    }


def extract_code_from_event(event):
    # Try to extract code from rawQueryString first
    raw_query_string = event.get("rawQueryString", "")
    query_params = parse_qs(raw_query_string)
    code = query_params.get("code", [None])[0]

    # If code is not found in rawQueryString, try the referer URL
    if code is None:
        referer_url = event["headers"].get("referer", "")
        parsed_url = urlparse(referer_url)
        query_params = parse_qs(parsed_url.query)
        code = query_params.get("code", [None])[0]

    print("Code:", code)
    return code


def extract_user_id_from_event(event):
    # Try to extract user_id (state) from rawQueryString first
    raw_query_string = event.get("rawQueryString", "")
    query_params = parse_qs(raw_query_string)
    user_id = query_params.get("state", [None])[0]

    # If user_id is not found in rawQueryString, try the referer URL
    if user_id is None:
        referer_url = event["headers"].get("referer", "")
        parsed_url = urlparse(referer_url)
        query_params = parse_qs(parsed_url.query)
        user_id = query_params.get("state", [None])[0]

    print("user_id:", user_id)
    return user_id


def exchange_code_for_tokens(code, user_id):
    token_url = "https://accounts.spotify.com/api/token"
    payload = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": HANDLE_SPOTIFY_AUTHORIZATION_LAMBDA_URL,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
    }

    response = requests.post(token_url, data=payload)
    tokens = response.json()

    print("tokens: ", tokens)
    access_token = tokens["access_token"]
    refresh_token = tokens.get("refresh_token")
    print("access_token: ", access_token, "refresh_token", refresh_token)

    set_spotify_user_access_tokens(user_id, access_token, refresh_token)
