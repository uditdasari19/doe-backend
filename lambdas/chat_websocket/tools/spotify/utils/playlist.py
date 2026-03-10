import requests
import base64

from auth_utils import fetch_third_party_credentials
from tools.spotify.utils.auth import refresh_access_token

# from tools.utils.auth import CLIENT_ID, CLIENT_SECRET, refresh_access_token


def fetch_playlists(url, headers):
    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        playlists = response.json().get("items", [])
        return [
            {
                "id": playlist["id"],
                "name": playlist["name"],
                "description": playlist.get("description", ""),
                "tracks": playlist["tracks"]["total"],
                "url": playlist["external_urls"]["spotify"],
            }
            for playlist in playlists
        ]
    return response.status_code, response.text


def fetch_user_playlists(user_id):

    tokens = fetch_third_party_credentials(user_id, "spotify")
    access_token = tokens["access_token"]
    refresh_token = tokens["refresh_token"]
    url = "https://api.spotify.com/v1/me/playlists"
    headers = {"Authorization": f"Bearer {access_token}"}

    playlists = fetch_playlists(url, headers)

    if isinstance(playlists, list):
        return playlists

    status_code, error_message = playlists

    if status_code == 401:
        print("Access token is invalid or expired. Attempting to refresh...")
        new_access_token = refresh_access_token(user_id, refresh_token)

        if new_access_token:
            headers["Authorization"] = f"Bearer {new_access_token}"
            playlists = fetch_playlists(url, headers)

            if isinstance(playlists, list):
                return playlists
            else:
                return "Please reauthorize your Spotify account."
        else:
            return "Failed to refresh token. Please reauthorize your Spotify account."

    return f"Error: {status_code} - {error_message}"


def create_playlist_request(access_token, playlist_name, description="", public=True):
    url = "https://api.spotify.com/v1/me/playlists"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    payload = {"name": playlist_name, "description": description, "public": public}

    response = requests.post(url, headers=headers, json=payload)

    if response.status_code == 201:
        playlist = response.json()
        return {
            "id": playlist["id"],
            "name": playlist["name"],
            "description": playlist.get("description", ""),
            "tracks": playlist["tracks"]["total"],
            "url": playlist["external_urls"]["spotify"],
        }
    return response.status_code, response.text


def create_playlist(user_id, playlist_name, description="", public=True):
    tokens = fetch_third_party_credentials(user_id, "spotify")
    access_token = tokens["access_token"]
    refresh_token = tokens["refresh_token"]

    result = create_playlist_request(access_token, playlist_name, description, public)

    if isinstance(result, dict):
        return result

    status_code, error_message = result

    if status_code == 401:
        print("Access token is invalid or expired. Attempting to refresh...")
        new_access_token = refresh_access_token(user_id, refresh_token)

        if new_access_token:
            result = create_playlist_request(
                new_access_token, playlist_name, description, public
            )
            if isinstance(result, dict):
                return result
            else:
                return "Please reauthorize your Spotify account."
        else:
            return "Failed to refresh token. Please reauthorize your Spotify account."

    return f"Error: {status_code} - {error_message}"


# print(create_playlist("jordan", "animals", "These are some animals", True))
