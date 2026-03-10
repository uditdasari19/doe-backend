import webbrowser
import urllib.parse
import requests
from auth_utils import set_gitlab_user_access_tokens

# TODO: FILL IN WITH REAL CREDENTIALS
CLIENT_ID = "GITLAB_CLIENT_ID"
CLIENT_SECRET = "GITLAB_CLIENT_SECRET"
HANDLE_GITLAB_AUTHORIZATION_LAMBDA_URL = (
    "https://pmrscffxz565r4d2h2j3hnh5gm0giuex.lambda-url.us-east-1.on.aws/"
)

GITLAB_SCOPES = [
    "api",
    "read_user",
    "read_repository",
    "write_repository",
]


def grant_user_authorization_to_doe(user_id):
    gitlab_auth_url = "https://gitlab.com/oauth/authorize"
    scopes = " ".join(GITLAB_SCOPES)
    state = user_id

    params = {
        "response_type": "code",
        "client_id": CLIENT_ID,
        "redirect_uri": HANDLE_GITLAB_AUTHORIZATION_LAMBDA_URL,
        "scope": scopes,
        "state": state,
    }

    authorization_url = f"{gitlab_auth_url}?{urllib.parse.urlencode(params)}"

    webbrowser.open(authorization_url)


def exchange_code_for_access_token(user_id, code):
    token_url = "https://gitlab.com/oauth/token"
    headers = {"Accept": "application/json"}
    payload = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "code": code,
        "grant_type": "authorization_code",
        "redirect_uri": HANDLE_GITLAB_AUTHORIZATION_LAMBDA_URL,
    }

    response = requests.post(token_url, headers=headers, data=payload)
    tokens = response.json()

    access_token = tokens.get("access_token")

    if access_token:
        set_gitlab_user_access_tokens(user_id, access_token)
        print("Access token:", access_token)
        return access_token
    else:
        print("Error intercambiando el código por el token:", tokens)
        return None
