from apify_client import ApifyClient
from langchain.tools import tool
import os
from typing_extensions import Annotated
from langchain.schema.runnable import RunnableConfig
API_TOKEN = os.environ["APIFY_API_TOKEN"]
# Initialize Apify client with API token
client = ApifyClient(API_TOKEN)

@tool
def fetch_threads(url: str, content_focus: str, config: RunnableConfig = None) -> list:
    """
    Fetches Threads posts from a given URL with specific content focus.

    Args:
        url: URL of the Threads post to scrape.
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show post content, author, likes, and comments with 2 images"
            - "show post content and author bio with 1 video"

    Returns:
        List containing enriched Threads posts tailored to the content focus (maximum 20 items).
    """
    run_input = {
        "urls": [url],
        "postsPerSource": 20,
    }

    print("////////////////////////////////////// Threads scraper", url)
    run = client.actor("curious_coder/threads-scraper").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= 20:
            break

    # Enrich the response with multimodal context
    return response


@tool
def fetch_threads_profile(username: str, content_focus: str, config: RunnableConfig = None) -> list:
    """
    Fetches a Threads profile for a given username with specific content focus.

    Args:
        username: Username of the Threads profile to scrape.
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show profile name, bio, and follower count with 3 images"
            - "show profile posts, likes, and comments with 2 videos"

    Returns:
        List containing enriched profile data tailored to the content focus (maximum 20 items).
    """
    print("////////////////////////////////////// Threads profile scraper", username)
    run_input = {"usernames": [username]}

    print("Fetching Threads Profile...")
    run = client.actor("apify/threads-profile-api-scraper").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= 20:
            break

    # Enrich the response with multimodal context
    return response
