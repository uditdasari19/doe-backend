from urllib.parse import parse_qs
import boto3
import json
import requests

from auth_utils import set_miro_user_access_token

CLIENT_ID = "3458764602304290065"
CLIENT_SECRET = "iXsPmOsqhXzvYrrESWwLsdPJpRLgcSdJ"
HANDLE_MIRO_AUTHORIZATION_LAMBDA_URL = (
    "https://skkvul2bumzklp7grtz52fa7fu0cyzuv.lambda-url.us-east-1.on.aws/"
)


def lambda_handler(event, context):
    print("handleevent", event)
    print("handlecontext", context)

    code = extract_code_from_event(event)
    user_id = extract_user_id_from_event(event)
    exchange_code_for_token(code, user_id)

    return {
        "statusCode": 200,
        "body": json.dumps("hello miro"),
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


def exchange_code_for_token(code, user_id):
    token_url = "https://api.miro.com/v1/oauth/token"

    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
    }
    payload = {
        "grant_type": "authorization_code",
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "code": code,
        "redirect_uri": HANDLE_MIRO_AUTHORIZATION_LAMBDA_URL,
    }

    response = requests.post(token_url, headers=headers, data=payload)
    token_data = response.json()

    print("token_data: ", token_data)

    if "error" in token_data:
        print(f"Error: {token_data['error']}")
        return False

    access_token = token_data["access_token"]
    print("access_token: ", access_token)

    set_miro_user_access_token(user_id, access_token)
    return True
