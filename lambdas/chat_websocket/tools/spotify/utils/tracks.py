import requests
import base64
from auth_utils import fetch_third_party_credentials
from tools.spotify.utils.auth import refresh_access_token


def extract_playlist_id(playlist_url):
    # Extracts the playlist ID from the Spotify URL
    return playlist_url.split("/")[-1].split("?")[0]


def fetch_tracks(url, headers):
    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        data = response.json()
        # Extract essential track information
        tracks = [
            {
                "id": track["track"]["id"],
                "name": track["track"]["name"],
                "artists": ", ".join(
                    artist["name"] for artist in track["track"]["artists"]
                ),
                "duration_ms": track["track"]["duration_ms"],
                "url": track["track"]["external_urls"]["spotify"],
                "url_to_stream_spotify_audio_on_user_device": track["track"].get(
                    "preview_url"
                ),  # Optional
            }
            for track in data["items"]
            if track["track"]  # Ensure track info exists
        ]
        return tracks  # Return only the list of tracks
    return response.status_code, response.text


def fetch_tracks_from_playlist(user_id, playlist_url):
    tokens = fetch_third_party_credentials(user_id, "spotify")
    print("tokens", tokens)
    access_token = tokens["access_token"]
    refresh_token = tokens["refresh_token"]
    playlist_id = extract_playlist_id(playlist_url)
    url = f"https://api.spotify.com/v1/playlists/{playlist_id}/tracks"
    headers = {"Authorization": f"Bearer {access_token}"}

    all_tracks = []

    while url:
        tracks_response = fetch_tracks(url, headers)
        print(tracks_response)

        if isinstance(tracks_response, list):
            all_tracks.extend(tracks_response)
            # If you want to handle pagination, you can still do it here with the previous method
            # Just fetch the next page URL if needed.
            # url = ... (you can implement pagination logic if necessary)
            return all_tracks  # Return the list of essential track info
        else:
            status_code, error_message = tracks_response

            if status_code == 401:
                print("Access token is invalid or expired. Attempting to refresh...")
                new_access_token = refresh_access_token(user_id, refresh_token)

                if new_access_token:
                    headers["Authorization"] = f"Bearer {new_access_token}"
                    continue  # Retry the request with the new token
                else:
                    return "Failed to refresh token. Please reauthorize your Spotify account."
            else:
                return f"Error fetching tracks: {status_code} - {error_message}"

    return all_tracks  # Return the list of essential track info


# print(
#     fetch_tracks_from_playlist(
#         "https://open.spotify.com/playlist/5pqPmr2Wd0fHO4bcfKa4S0", "jordan"
#     )
# )


def add_tracks_to_playlist(user_id, playlist_id, track_uris):
    """
    Add one or more tracks to a Spotify playlist.

    :param user_id: Spotify user ID
    :param playlist_id: ID of the playlist to add tracks to
    :param track_uris: Single track URI as a string or list of track URIs
    :return: Dictionary with success message or error
    """
    tokens = fetch_third_party_credentials(user_id, "spotify")
    access_token = tokens["access_token"]
    refresh_token = tokens["refresh_token"]
    url = f"https://api.spotify.com/v1/playlists/{playlist_id}/tracks"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    # Ensure track_uris is a list
    if isinstance(track_uris, str):
        track_uris = [track_uris]

    data = {"uris": track_uris}

    def make_request():
        response = requests.post(url, headers=headers, json=data)
        if response.status_code == 201:
            track_count = len(track_uris)
            return {
                "message": f"{track_count} track{'s' if track_count > 1 else ''} added successfully"
            }
        return None

    response_data = make_request()
    if response_data:
        return response_data

    # If we get here, the first request failed. Try refreshing the token.
    print("Access token is invalid or expired. Attempting to refresh...")
    new_access_token = refresh_access_token(user_id, refresh_token)
    if new_access_token:
        headers["Authorization"] = f"Bearer {new_access_token}"
        response_data = make_request()
        if response_data:
            return response_data

    # If we get here, both attempts failed
    return {"error": "Failed to add tracks. Please reauthorize your Spotify account."}


import requests
import boto3
from botocore.exceptions import ClientError
import os
from urllib.parse import urlparse


def fetch_and_upload_preview_audio(preview_url):
    """
    Fetch audio preview from Spotify track URL and upload to S3.

    Args:
    preview_url (str): Spotify track preview URL

    Returns:
    str: S3 file name of the uploaded audio file
    """
    # Extract file name from URL
    file_name = os.path.basename(urlparse(preview_url).path)

    # Fetch audio content
    response = requests.get(preview_url)
    if response.status_code != 200:
        raise Exception(f"Failed to fetch audio: HTTP {response.status_code}")

    audio_content = response.content

    # Upload to S3
    s3_client = boto3.client("s3")
    bucket_name = "your-s3-bucket-name"
    s3_folder = "spotify_previews"
    s3_file_name = f"{s3_folder}/{file_name}"

    try:
        s3_client.put_object(Bucket=bucket_name, Key=s3_file_name, Body=audio_content)
    except ClientError as e:
        raise Exception(f"Failed to upload to S3: {str(e)}")

    return s3_file_name


# Example usage:
# s3_file = fetch_and_upload_preview_audio('https://p.scdn.co/mp3-preview/...')
# print(f"Uploaded to S3: {s3_file}")
