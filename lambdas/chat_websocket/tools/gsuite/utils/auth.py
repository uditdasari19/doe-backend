import webbrowser
import urllib.parse
import requests

from auth_utils import set_gsuite_user_access_tokens

CLIENT_ID = "607254279297-npcggcugo9mla5l5usf7l6mkhog0kphq.apps.googleusercontent.com"
CLIENT_SECRET = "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"

HANDLE_GSUITE_AUTHORIZATION_LAMBDA_URL = (
    "https://tjzlge4d7cui76bjvbve5irbnq0widne.lambda-url.us-east-1.on.aws/"
)

GMAIL_SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.compose",
    "https://www.googleapis.com/auth/gmail.modify",
]

CALENDAR_SCOPES = [
    "https://www.googleapis.com/auth/calendar",
    "https://www.googleapis.com/auth/calendar.events",
    "https://www.googleapis.com/auth/calendar.events.readonly",
    "https://www.googleapis.com/auth/calendar.readonly",
    "https://www.googleapis.com/auth/calendar.settings.readonly",
]

DOCS_SCOPES = [
    "https://www.googleapis.com/auth/documents",
    "https://www.googleapis.com/auth/documents.readonly",
    "https://www.googleapis.com/auth/drive",
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/drive.readonly",
]

SHEETS_SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/spreadsheets.readonly",
]

SLIDES_SCOPES = [
    "https://www.googleapis.com/auth/presentations",
    "https://www.googleapis.com/auth/presentations.readonly",
]

ALL_SCOPES = (
    GMAIL_SCOPES + CALENDAR_SCOPES + DOCS_SCOPES + SHEETS_SCOPES + SLIDES_SCOPES
)


def grant_user_authorization_to_doe(user_id):
    scopes = " ".join(ALL_SCOPES)
    authorization_url = (
        "https://accounts.google.com/o/oauth2/v2/auth"
        f"?scope={urllib.parse.quote(scopes)}"
        f"&client_id={CLIENT_ID}"
        "&response_type=code"
        f"&redirect_uri={urllib.parse.quote(HANDLE_GSUITE_AUTHORIZATION_LAMBDA_URL)}"
        f"&state={user_id}"
        "&access_type=offline"
        "&prompt=consent"
    )
    webbrowser.open(authorization_url)


# Example usage
# grant_user_authorization_to_doe("jordan")


def refresh_access_token(user_id, refresh_token):
    refresh_url = "https://oauth2.googleapis.com/token"
    payload = {
        "grant_type": "refresh_token",
        "refresh_token": refresh_token,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
    }
    response = requests.post(refresh_url, data=payload)
    tokens = response.json()

    new_access_token = tokens["access_token"]

    print("new_access_token", new_access_token)

    # Update tokens in database.
    set_gsuite_user_access_tokens(user_id, new_access_token, refresh_token)
    return new_access_token
