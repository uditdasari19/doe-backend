import webbrowser
import urllib.parse
import requests
from auth_utils import set_notion_user_access_tokens

CLIENT_ID = "117d872b-594c-80e4-af28-003732ac6f1e"
CLIENT_SECRET = "secret_k9JRyHDTliKrDfJJPdIkzgJmmdOnfs2OkhSWutNoPX4"

HANDLE_NOTION_AUTHORIZATION_LAMBDA_URL = (
    "https://k5yvb7auw3smvgjeksvud5it3a0aasfj.lambda-url.us-east-1.on.aws/"
)


def grant_user_authorization_to_doe(user_id):
    notion_auth_url = "https://api.notion.com/v1/oauth/authorize"

    params = {
        "client_id": CLIENT_ID,
        "redirect_uri": HANDLE_NOTION_AUTHORIZATION_LAMBDA_URL,
        "response_type": "code",
        "owner": "user",
        "state": user_id,
    }

    authorization_url = f"{notion_auth_url}?{urllib.parse.urlencode(params)}"
    webbrowser.open(authorization_url)


def refresh_access_token(user_id, refresh_token):
    token_url = "https://api.notion.com/v1/oauth/token"
    headers = {
        "Authorization": f"Basic {urllib.parse.b64encode(f'{CLIENT_ID}:{CLIENT_SECRET}'.encode()).decode()}",
        "Content-Type": "application/json",
    }
    data = {"grant_type": "refresh_token", "refresh_token": refresh_token}
    response = requests.post(token_url, headers=headers, json=data)
    tokens = response.json()

    new_access_token = tokens["access_token"]
    new_refresh_token = tokens.get("refresh_token", refresh_token)

    # Update tokens in database
    set_notion_user_access_tokens(user_id, new_access_token, new_refresh_token)
    return new_access_token
