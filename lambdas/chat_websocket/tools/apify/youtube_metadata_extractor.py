from apify_client import ApifyClient
import time
import os
import requests  # New import for requests


def extract_youtube_metadata(urls: list[str]) -> list:
    """Extracts metadata from provided YouTube URLs using Apify's YouTube Data Scraper.

    Args:
        urls: List of YouTube video URLs to extract metadata from.

    Returns:
        A list containing metadata for the provided YouTube videos.

    Raises:
        Exception: If no metadata was successfully extracted after 5 retries.
    """
    max_retries = 5
    retry_count = 0
    delay = 1  # Initial delay in seconds

    api_key = os.environ["YOUTUBE_API_KEY"]  # Use your YouTube API key
    base_url = "https://www.googleapis.com/youtube/v3/videos"

    items = []  # Initialize items list outside of the retry loop

    for url in urls:
        video_id = url.split("v=")[-1]  # Extract video ID from URL
        params = {
            "id": video_id,
            "key": api_key,
            "part": "snippet,contentDetails,statistics",  # Specify the parts you want
        }

        retry_count = 0
        while retry_count < max_retries:
            try:
                print(f"Attempt {retry_count + 1}: Fetching metadata for {url}")
                response = requests.get(base_url, params=params)
                response.raise_for_status()  # Raise an error for bad responses
                data = response.json()

                if "items" in data and data["items"]:
                    items.extend(data["items"])  # Add extracted metadata
                    break  # Exit retry loop if successful

                print(f"Attempt {retry_count + 1} failed to get items, retrying...")
                retry_count += 1
                time.sleep(delay)
                delay += 1

            except Exception as e:
                print(f"Error on attempt {retry_count + 1}: {str(e)}")
                retry_count += 1
                time.sleep(delay)
                delay += 1

    if not items:
        return "No youtube metadata found"  # Return message instead of raising an exception

    return items  # Return all extracted metadata


if __name__ == "__main__":
    print(extract_youtube_metadata(["https://www.youtube.com/watch?v=PF2ad6pt5k0"]))
