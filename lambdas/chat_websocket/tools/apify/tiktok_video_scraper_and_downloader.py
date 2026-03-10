from apify_client import ApifyClient
from langchain.tools import tool
import os
from typing_extensions import Annotated
from langchain.schema.runnable import RunnableConfig

# Get your Apify API token from environment variables
API_TOKEN = os.environ["APIFY_API_TOKEN"]

# Initialize the Apify client with the API token
client = ApifyClient(API_TOKEN)


@tool
def fetch_tiktok_videos(
    content_focus: str,
    post_urls: list,
    should_download_videos: bool = True,
    should_download_covers: bool = True,
    should_download_subtitles: bool = True,
    should_download_slideshow_images: bool = True,
    video_kv_store_id_or_name: str = None,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches TikTok video data using the Apify TikTok Video Scraper.

    Args:
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show video title, author, views, and likes with 3 thumbnails"
            - "show video description, hashtags, and comments with 1 video"
        post_urls: List of TikTok video URLs to scrape (required).
        should_download_videos: Whether to download the TikTok videos (default is True).
        should_download_covers: Whether to download video thumbnails (default is True).
        should_download_subtitles: Whether to download subtitles (if available) (default is True).
        video_kv_store_id_or_name: Name or ID of the Key-Value Store for saving media files (optional).

    Returns:
        A list containing enriched TikTok video data.
    """
    print("////////////////////////////////////// TikTok Video Scraper initiated")
    print(
        f"Post URLs: {post_urls}, Download Videos: {should_download_videos}, Content Focus: {content_focus}"
    )

    # Prepare the input for the TikTok Video Scraper actor
    run_input = {
        "postURLs": post_urls,
        "shouldDownloadVideos": should_download_videos,
        "shouldDownloadCovers": should_download_covers,
        "shouldDownloadSubtitles": should_download_subtitles,
        "shouldDownloadSlideshowImages": should_download_slideshow_images,
        "videoKvStoreIdOrName": video_kv_store_id_or_name,
    }

    # Remove unused keys
    run_input = {k: v for k, v in run_input.items() if v is not None}

    print("Fetching TikTok videos...")
    # Run the Apify TikTok Video Scraper actor
    run = client.actor("clockworks/tiktok-video-scraper").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)

    # Enrich the response with multimodal context
    return response
