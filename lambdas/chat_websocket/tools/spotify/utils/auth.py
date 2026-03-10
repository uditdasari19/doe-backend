import webbrowser

import urllib.parse
import requests

from auth_utils import set_spotify_user_access_tokens

# from auth_utils import set_spotify_user_access_tokens

CLIENT_ID = "35c96878495a414992ffdfb5881d4106"
CLIENT_SECRET = "1ab9a102d42c430c8b7a319fa52aa180"


def grant_user_authorization_to_doe(user_id):
    spotify_auth_url = "https://accounts.spotify.com/authorize"
    scopes = [
        "ugc-image-upload",
        "user-read-playback-state",
        "user-modify-playback-state",
        "user-read-currently-playing",
        "app-remote-control",
        "streaming",
        "playlist-read-private",
        "playlist-read-collaborative",
        "playlist-modify-private",
        "playlist-modify-public",
        "user-follow-modify",
        "user-follow-read",
        "user-read-playback-position",
        "user-top-read",
        "user-read-recently-played",
        "user-library-modify",
        "user-library-read",
        "user-read-email",
        "user-read-private",
    ]
    state = "your_generated_unique_state"
    HANDLE_SPOTIFY_AUTHORIZATION_LAMBDA_URL = (
        "https://iqydg7wwbkbnxydfr6jop2z5i40wttja.lambda-url.us-east-1.on.aws/"
    )

    params = {
        "response_type": "code",
        "client_id": CLIENT_ID,
        "redirect_uri": HANDLE_SPOTIFY_AUTHORIZATION_LAMBDA_URL,
        "scope": " ".join(scopes),
        "state": user_id,
    }

    authorization_url = f"{spotify_auth_url}?{urllib.parse.urlencode(params)}"
    webbrowser.open(authorization_url)


def refresh_access_token(user_id, refresh_token):
    refresh_url = "https://accounts.spotify.com/api/token"
    payload = {
        "grant_type": "refresh_token",
        "refresh_token": refresh_token,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
    }
    response = requests.post(refresh_url, data=payload)
    tokens = response.json()
    print("tokens:", tokens)

    new_access_token = tokens["access_token"]

    # Update stored tokens and their expiry times
    # store_token_info(new_access_token, new_expires_in)
    print("new_access_token", new_access_token)

    # Update tokens in database.
    set_spotify_user_access_tokens(user_id, new_access_token, refresh_token)
    return new_access_token


# import subprocess

# subprocess.run(
#     [
#         "mpv",  # Add this instruction to readme
#         "https://p.scdn.co/mp3-preview/c43dd07043b29e800c1a65b3a0102861fa3cf418?cid=35c96878495a414992ffdfb5881d4106",
#     ]
# )
