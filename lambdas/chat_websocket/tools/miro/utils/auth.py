import webbrowser
import urllib.parse
import requests

# from auth_utils import set_miro_user_access_token

CLIENT_ID = "3458764602304290065"
CLIENT_SECRET = "iXsPmOsqhXzvYrrESWwLsdPJpRLgcSdJ"

HANDLE_MIRO_AUTHORIZATION_LAMBDA_URL = (
    "https://skkvul2bumzklp7grtz52fa7fu0cyzuv.lambda-url.us-east-1.on.aws/"
)


def grant_user_authorization_to_doe(user_id):
    authorization_url = (
        "https://miro.com/app-install/?response_type=code"
        f"&client_id={CLIENT_ID}"
        f"&redirect_uri={urllib.parse.quote(HANDLE_MIRO_AUTHORIZATION_LAMBDA_URL)}"
        f"&state={user_id}"
    )
    webbrowser.open(authorization_url)


# def refresh_access_token(user_id, refresh_token):
#     token_url = "https://api.miro.com/v2/oauth/token"
#     headers = {
#         "Content-Type": "application/x-www-form-urlencoded",
#     }
#     data = {
#         "grant_type": "refresh_token",
#         "client_id": CLIENT_ID,
#         "client_secret": CLIENT_SECRET,
#         "refresh_token": refresh_token,
#     }
#     response = requests.post(token_url, headers=headers, data=data)
#     tokens = response.json()

#     new_access_token = tokens["access_token"]
#     new_refresh_token = tokens.get("refresh_token", refresh_token)

#     # Update tokens in database
#     set_miro_user_access_token(user_id, new_access_token)
#     return new_access_token


# grant_user_authorization_to_doe("jordan")
