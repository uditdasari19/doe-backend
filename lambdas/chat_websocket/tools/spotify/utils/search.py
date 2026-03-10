import requests
from auth_utils import fetch_third_party_credentials
from tools.spotify.utils.auth import refresh_access_token


def perform_spotify_search(access_token, query, type="track", limit=20):
    url = "https://api.spotify.com/v1/search"
    headers = {"Authorization": f"Bearer {access_token}"}
    params = {"q": query, "type": type, "limit": limit}

    response = requests.get(url, headers=headers, params=params)

    if response.status_code == 200:
        data = response.json()
        if type == "track":
            results = [
                {
                    "id": item["id"],
                    "name": item["name"],
                    "artists": ", ".join(artist["name"] for artist in item["artists"]),
                    "album": item["album"]["name"],
                    "url": item["external_urls"]["spotify"],
                    "url_to_stream_spotify_audio_on_user_device": item.get(
                        "preview_url"
                    ),
                }
                for item in data["tracks"]["items"]
            ]
        elif type == "artist":
            results = [
                {
                    "id": item["id"],
                    "name": item["name"],
                    "genres": ", ".join(item["genres"]),
                    "popularity": item["popularity"],
                    "url": item["external_urls"]["spotify"],
                }
                for item in data["artists"]["items"]
            ]
        elif type == "album":
            results = [
                {
                    "id": item["id"],
                    "name": item["name"],
                    "artists": ", ".join(artist["name"] for artist in item["artists"]),
                    "release_date": item["release_date"],
                    "url": item["external_urls"]["spotify"],
                }
                for item in data["albums"]["items"]
            ]
        else:
            return f"Unsupported search type: {type}"

        return results, response.status_code, None
    else:
        return None, response.status_code, response.text


def search_spotify(user_id, query, type="track", limit=20):
    tokens = fetch_third_party_credentials(user_id, "spotify")
    access_token = tokens["access_token"]
    refresh_token = tokens["refresh_token"]

    # Perform search with current token
    results, status_code, error_text = perform_spotify_search(
        access_token, query, type, limit
    )
    print("perform_spotify_search results:", results)
    print("status_code:", status_code)
    print("error_text:", error_text)
    if results is not None:
        return results

    # If first attempt fails, try refreshing the token
    if status_code == 401:
        print("Access token is invalid or expired. Attempting to refresh...")
        new_access_token = refresh_access_token(user_id, refresh_token)
        print("new_access_token:", new_access_token)
        if new_access_token:
            results, status_code, error_text = perform_spotify_search(
                new_access_token, query, type, limit
            )
            if results is not None:
                return results

    # If both attempts fail, ask user to reauthorize
    return "Failed to search Spotify. Please reauthorize your Spotify account."


# Example usage:
# results = search_spotify("jordan", "Bohemian Rhapsody", type="track", limit=5)
# print(results)
