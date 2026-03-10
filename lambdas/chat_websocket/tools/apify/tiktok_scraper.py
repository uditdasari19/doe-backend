from apify_client import ApifyClient
from langchain.tools import tool
import os
from typing_extensions import Annotated
from langchain.schema.runnable import RunnableConfig

API_TOKEN = os.environ["APIFY_API_TOKEN"]
# Initialize Apify client with API token
client = ApifyClient(API_TOKEN)


@tool
def fetch_tiktok_hashtag(
    hashtag: str,
    content_focus: str,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches TikTok posts for a given hashtag using Apify scraper.

    Args:
        hashtag: The hashtag to search for (without #).
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show post caption, author, and like count with 5 images"
            - "show post content, hashtags, and comments with 2 videos"

    Returns:
        List of TikTok posts containing enriched post data (max 50 results).
    """
    run_input = {
        "hashtags": [hashtag],
        "resultsPerPage": 50,  # Limit to 50 results
    }

    print("////////////////////////////////////// TikTok hashtag scraper", hashtag)
    run = client.actor("clockworks/free-tiktok-scraper").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        if len(response) >= 50:  # Extra check to ensure max 50 results
            break
        response.append(item)

    # Enrich the response with multimodal context
    return response


@tool
def fetch_tiktok_post(
    post_url: str,
    content_focus: str,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches comments for a specific TikTok post URL using Apify scraper.

    Args:
        post_url: The full URL of the TikTok post.
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show comment text, author name, and like count"
            - "show comments, replies with 3 videos"

    Returns:
        List of comments on the TikTok post containing enriched data (max 50 results).
    """
    run_input = {
        "postURLs": [post_url],
        "commentsPerPost": 50,  # Limit to 50 comments
        "maxRepliesPerComment": 50,
    }

    print("////////////////////////////////////// TikTok post scraper", post_url)
    run = client.actor("clockworks/tiktok-comments-scraper").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        if len(response) >= 50:  # Extra check to ensure max 50 results
            break
        response.append(item)

    # Enrich the response with multimodal context
    return response
