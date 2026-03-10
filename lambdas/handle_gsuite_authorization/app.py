from urllib.parse import parse_qs
import boto3
import json
import requests

from auth_utils import set_gsuite_user_access_tokens

CLIENT_ID = "607254279297-npcggcugo9mla5l5usf7l6mkhog0kphq.apps.googleusercontent.com"
CLIENT_SECRET = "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"
HANDLE_GSUITE_AUTHORIZATION_LAMBDA_URL = (
    "https://tjzlge4d7cui76bjvbve5irbnq0widne.lambda-url.us-east-1.on.aws/"
)


def lambda_handler(event, context):
    print("handleevent", event)
    print("handlecontext", context)

    code = extract_code_from_event(event)
    user_id = extract_user_id_from_event(event)
    exchange_code_for_tokens(code, user_id)

    return {
        "statusCode": 200,
        "body": json.dumps("hello gsuite"),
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
    token_url = "https://oauth2.googleapis.com/token"
    payload = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": HANDLE_GSUITE_AUTHORIZATION_LAMBDA_URL,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
    }

    response = requests.post(token_url, data=payload)
    tokens = response.json()

    print("tokens: ", tokens)
    access_token = tokens["access_token"]
    refresh_token = tokens.get("refresh_token")
    print("access_token: ", access_token, "refresh_token", refresh_token)

    set_gsuite_user_access_tokens(user_id, access_token, refresh_token)
