from apify_client import ApifyClient
import time
import os

API_TOKEN = os.environ["APIFY_API_TOKEN"]
# Initialize Apify client with API token
client = ApifyClient(API_TOKEN)


def download_youtube_videos(urls: list[str]) -> list:
    """Downloads videos from provided YouTube URLs using Apify's YouTube downloader.

    Args:
        urls: List of YouTube video URLs to download. Each URL should be a valid YouTube video URL.

    Returns:
        A list containing metadata and download information for up to 3 downloaded videos.

    Raises:
        Exception: If no videos were successfully downloaded after 5 retries.
    """
    max_retries = 5
    retry_count = 0
    delay = 1  # Initial delay in seconds

    while retry_count < max_retries:
        try:
            # Configure input for Apify actor
            run_input = {
                "startUrls": urls,  # List of YouTube URLs to process
                "quality": "720",
                "useFfmpeg": False,
                "proxy": {
                    "useApifyProxy": True
                },  # Use Apify's proxy to avoid rate limiting
            }

            print(f"Attempt {retry_count + 1}: Initializing download for", urls)
            # Start the Apify actor and wait for it to finish
            run = client.actor("epctex/youtube-video-downloader").call(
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
    download_youtube_videos(["https://www.youtube.com/watch?v=PF2ad6pt5k0"])
