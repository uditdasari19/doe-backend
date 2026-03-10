from apify_client import ApifyClient
import time
import os
from langchain.schema.runnable import RunnableConfig

API_TOKEN = os.environ["APIFY_API_TOKEN"]
API_TOKEN = os.environ["APIFY_API_TOKEN"]
# Initialize Apify client with API token
client = ApifyClient(API_TOKEN)


def fetch_vimeo_videos(
    download_urls: list[str],
    start_urls_with_password: list[dict] = None,
    quality: str = "medium",
    config: RunnableConfig = None,
) -> list:
    """
    Download Vimeo videos for the given list of URLs using Apify's Vimeo scraper.

    Args:
        download_urls: List of Vimeo video URLs to download.
        start_urls_with_password: List of dictionaries containing URLs and their passwords (optional).
        quality: Desired video quality (default is "medium").

    Returns:
        A list of dictionaries containing 'sourceUrl' and 'downloadUrl'.
        Example: [{'sourceUrl': 'https://vimeo.com/693117164', 'downloadUrl': 'https://vimeo.com/693117164/download'}]

    Raises:
        Exception: If no videos were successfully downloaded after retries.
    """
    max_retries = 5
    retry_count = 0
    delay = 1  # Initial delay in seconds

    # Ensure the `start_urls_with_password` is a list of dictionaries
    start_urls_with_password = start_urls_with_password or []

    while retry_count < max_retries:
        try:
            # Configure input for Apify actor
            run_input = {
                "startUrls": download_urls,  # Flat list of URLs
                "startUrlsWithPassword": start_urls_with_password,  # URLs with passwords
                "quality": quality,  # Desired video quality
                "useProxyForDownload": True,  # Use proxy for video download
                "proxy": {"useApifyProxy": True},  # Use Apify's proxy configuration
            }

            print(
                f"Attempt {retry_count + 1}: Starting Vimeo download for {download_urls}"
            )
            # Start the Apify Vimeo video downloader actor
            run = client.actor("epctex/vimeo-video-downloader").call(
                run_input=run_input, memory_mbytes=16384
            )
            print(run)

            # Collect all items in a list
            items = []
            for item in client.dataset(run["defaultDatasetId"]).iterate_items():
                items.append(item)
                print(item)

            if items:
                return items  # Return all downloaded items

            print(f"Attempt {retry_count + 1} failed to get items, retrying...")
            retry_count += 1
            time.sleep(delay)
            delay += 1

        except Exception as e:
            print(f"Error on attempt {retry_count + 1}: {str(e)}")
            retry_count += 1
            time.sleep(delay)
            delay += 1

    raise Exception("No videos were downloaded after retries")


if __name__ == "__main__":
    fetch_vimeo_videos(
        download_urls=["https://vimeo.com/1028566830"],
        start_urls_with_password=[
            {"url": "https://vimeo.com/693117164", "password": ""}
        ],
    )
