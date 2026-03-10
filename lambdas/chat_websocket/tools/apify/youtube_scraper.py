from apify_client import ApifyClient
from langchain.tools import tool
import os
from typing_extensions import Annotated
from langchain.schema.runnable import RunnableConfig

# Get your Apify API token from environment variables
API_TOKEN = os.environ["APIFY_API_TOKEN"]

# Initialize Apify client with the API token
client = ApifyClient(API_TOKEN)


@tool
def fetch_youtube_videos(
    content_focus: str,
    search_queries: list = None,
    max_results: int = 10000,
    max_results_shorts: int = 1000,
    max_result_streams: int = 1000,
    start_urls: list = None,
    download_subtitles: bool = False,
    subtitles_language: str = "any",
    sorting_order: str = "relevance",
    date_filter: str = None,
    video_type: str = None,
    length_filter: str = None,
    is_hd: bool = False,
    is_4k: bool = False,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches video data from YouTube using the Apify YouTube scraper with multimodal enrichment.

    Args:
        content_focus: Specify explicitly what information you need and in what format.
            Examples:
            - "show title, description, and view count with 3 images"
            - "show channel name, subscribers, and top comments with 2 videos"
        search_queries: A list of search terms (optional).
        max_results: Maximum number of regular videos to fetch (default is 10000).
        max_results_shorts: Maximum number of Shorts to fetch (default is 1000).
        max_result_streams: Maximum number of Streams to fetch (default is 1000).
        start_urls: A list of YouTube URLs to scrape (optional).
        download_subtitles: Whether to download subtitles (default is False).
        subtitles_language: Language for subtitles (default is "any").
        sorting_order: Sorting parameter for search results (default is "relevance").
        date_filter: Date filter for video uploads (optional).
        video_type: Filter for video types (optional).
        length_filter: Filter for video length (optional).
        is_hd: Whether to apply the HD filter (default is False).
        is_4k: Whether to apply the 4K filter (default is False).

    Returns:
        A list containing enriched video data based on content focus.
    """
    print("////////////////////////////////////// YouTube scraper initiated")
    print(f"Search Queries: {search_queries}, Max Results: {max_results}")

    # Prepare the input for the YouTube scraper actor
    run_input = {
        "searchQueries": search_queries or [],
        "maxResults": max_results,
        "maxResultsShorts": max_results_shorts,
        "maxResultStreams": max_result_streams,
        "startUrls": start_urls or [],
        "downloadSubtitles": download_subtitles,
        "subtitlesLanguage": subtitles_language,
        "sortingOrder": sorting_order,
        "dateFilter": date_filter,
        "videoType": video_type,
        "lengthFilter": length_filter,
        "isHD": is_hd,
        "is4K": is_4k,
    }

    print("Fetching YouTube videos...")
    run = client.actor("streamers/youtube-scraper").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= max_results:  # Stop fetching after reaching the max results
            break

    # Enrich the response with multimodal context
    return response


@tool
def fetch_youtube_channel_videos(
    content_focus: str,
    start_urls: list = [{"url": "https://www.youtube.com/@Apify"}],
    max_results: int = 10000,
    max_results_shorts: int = 1000,
    max_result_streams: int = 1000,
    oldest_post_date: str = None,
    scrape_last_n_days: int = None,
    sort_videos_by: str = "NEWEST",
    config: RunnableConfig = None,
) -> list:
    """
    Fetches video data from specified YouTube channels using the Apify YouTube Channel scraper with multimodal enrichment.

    Args:
        content_focus: Specify explicitly what information you need and in what format.
            Examples:
            - "show channel name, subscriber count, and recent videos with 2 images"
            - "show top 3 videos, titles, and descriptions with 1 video preview"
        start_urls: A list of channel URLs to scrape (default is [{"url": "https://www.youtube.com/@Apify"}]).
        max_results: Maximum number of regular videos to fetch per channel (default is 10).
        max_results_shorts: Maximum number of Shorts videos to fetch per channel (default is 0).
        max_result_streams: Maximum number of Streams to fetch per channel (default is 0).
        oldest_post_date: Only fetch videos uploaded on or after this date (optional).
        scrape_last_n_days: Fetch videos uploaded in the last N days (optional).
        sort_videos_by: Sorting order for videos ("NEWEST", "POPULAR", "OLDEST"; default is "NEWEST").

    Returns:
        A list containing enriched video data from the specified YouTube channels.
    """
    print("////////////////////////////////////// YouTube Channel scraper initiated")
    print(f"Start URLs: {start_urls}, Max Results: {max_results}")

    # Prepare the input for the YouTube Channel scraper actor
    run_input = {
        "startUrls": start_urls,
        "maxResults": max_results,
        "maxResultsShorts": max_results_shorts,
        "maxResultStreams": max_result_streams,
        "oldestPostDate": oldest_post_date,
        "scrapeLastNDays": scrape_last_n_days,
        "sortVideosBy": sort_videos_by,
    }

    print("Fetching YouTube channel videos...")
    run = client.actor("streamers/youtube-channel-scraper").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= max_results:  # Stop fetching after reaching the max results
            break

    # Enrich the response with multimodal context
    return response


@tool
def fetch_youtube_shorts(
    content_focus: str,
    channels: list = ["rainbowicecream9780"],
    max_results_shorts: int = 10000,
    oldest_post_date_shorts: str = None,
    scrape_last_n_days_shorts: int = None,
    sort_channel_shorts_by: str = "NEWEST",
    config: RunnableConfig = None,
) -> list:
    """
    Fetches Shorts video data from specified YouTube channels using the Apify YouTube Shorts scraper with multimodal enrichment.

    Args:
        content_focus: Specify explicitly what information you need and in what format.
            Examples:
            - "show channel name, total Shorts, and views with 3 images"
            - "show Shorts titles, views, and comments with 2 video previews"
        channels: A list of channel usernames or URLs to scrape Shorts from (default is ["rainbowicecream9780"]).
        max_results_shorts: Maximum number of Shorts videos to fetch per channel (default is 10000).
        oldest_post_date_shorts: Only fetch Shorts uploaded on or after this date (optional).
        scrape_last_n_days_shorts: Fetch Shorts uploaded in the last N days (optional).
        sort_channel_shorts_by: Sorting order for Shorts ("NEWEST" or "POPULAR"; default is "NEWEST").

    Returns:
        A list containing enriched Shorts video data from the specified YouTube channels.
    """
    print("////////////////////////////////////// YouTube Shorts scraper initiated")
    print(f"Channels: {channels}, Max Results Shorts: {max_results_shorts}")

    # Prepare the input for the YouTube Shorts scraper actor
    run_input = {
        "channels": channels,
        "maxResultsShorts": max_results_shorts,
        "oldestPostDateShorts": oldest_post_date_shorts,
        "scrapeLastNDaysShorts": scrape_last_n_days_shorts,
        "sortChannelShortsBy": sort_channel_shorts_by,
    }

    print("Fetching YouTube Shorts videos...")
    run = client.actor("streamers/youtube-shorts-scraper").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if (
            len(response) >= max_results_shorts
        ):  # Stop fetching after reaching the max results
            break

    # Enrich the response with multimodal context
    return response


@tool
def fetch_youtube_video_comments(
    content_focus: str,
    start_urls: list = [{"url": "https://www.youtube.com/watch?v=xObhZ0Ga7EQ"}],
    max_comments: int = 10000,
    comments_sort_by: str = "1",
    config: RunnableConfig = None,
) -> list:
    """
    Fetches comments from specific YouTube videos using the Apify YouTube Comments scraper with multimodal enrichment.

    Args:
        content_focus: Specify explicitly what information you need and in what format.
            Examples:
            - "show top 5 comments, likes, and replies with 2 user profile pictures"
            - "show comment text, timestamps, and likes"
        start_urls: A list of video URLs to scrape comments from (default is [{"url": "https://www.youtube.com/watch?v=xObhZ0Ga7EQ"}]).
        max_comments: Maximum number of comments to scrape per video (default is 10000). Use 0 to skip comments.
        comments_sort_by: Sorting order for comments ("0" for Top Comments, "1" for Newest First; default is "1").

    Returns:
        A list containing enriched comment data from the specified YouTube videos.
    """
    print("////////////////////////////////////// YouTube Comments scraper initiated")
    print(f"Start URLs: {start_urls}, Max Comments: {max_comments}")

    # Prepare the input for the YouTube Comments scraper actor
    run_input = {
        "startUrls": start_urls,
        "maxComments": max_comments,
        "commentsSortBy": comments_sort_by,
    }

    print("Fetching YouTube video comments...")
    run = client.actor("streamers/youtube-comments-scraper").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if (
            len(response) >= max_comments
        ):  # Stop fetching after reaching the max comments
            break

    # Enrich the response with multimodal context
    return response
