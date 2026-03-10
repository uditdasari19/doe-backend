from apify_client import ApifyClient
from langchain.tools import tool
import os
from typing_extensions import Annotated
from langchain.schema.runnable import RunnableConfig

API_TOKEN = os.environ["APIFY_API_TOKEN"]
# Initialize Apify client with API token
client = ApifyClient(API_TOKEN)


@tool
def fetch_instagram_posts(
    username: str,
    content_focus: str,
    config: RunnableConfig = None,
) -> list:
    """Fetches recent Instagram posts for a given username.

    Args:
        username: Instagram username to fetch posts for.
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show post captions, likes, and comments with 3 images"
            - "show post captions, hashtags, and geotags with 2 videos"

    Returns:
        List of enriched Instagram posts tailored to `content_focus` (max 20 results).
    """
    print("////////////////////////////////////// Instagram posts scraper", username)
    print(f"Content Focus: {content_focus}")

    # Prepare the Actor input
    run_input = {
        "username": [username],
        "resultsLimit": 20,
    }

    # Run the Actor and wait for it to finish
    run = client.actor("apify/instagram-post-scraper").call(run_input=run_input)

    # Fetch Actor results from the run's dataset
    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= 20:  # Limit results to 20
            break

    # Enrich the response with multimodal context
    return response


if __name__ == "__main__":
    print(
        fetch_instagram_posts(
            "ronaldo", "show post captions, likes, and comments with 3 images"
        )
    )


@tool
def fetch_instagram_reels(
    username: str,
    content_focus: str,
    config: RunnableConfig = None,
) -> list:
    """Fetches recent Instagram reels for a given username.

    Args:
        username: Instagram username to fetch reels for.
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show reel captions, views, and shares with 5 videos"
            - "show reel hashtags, likes, and geotags with 3 images"

    Returns:
        List of enriched Instagram reels tailored to `content_focus` (max 20 results).
    """
    print("////////////////////////////////////// Instagram reels scraper", username)
    print(f"Content Focus: {content_focus}")

    # Prepare the Actor input
    run_input = {
        "username": [username],
        "resultsLimit": 20,
    }

    # Run the Actor and wait for it to finish
    run = client.actor("apify/instagram-reel-scraper").call(run_input=run_input)

    # Fetch Actor results from the run's dataset
    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= 20:  # Limit results to 20
            break

    # Enrich the response with multimodal context
    return response
