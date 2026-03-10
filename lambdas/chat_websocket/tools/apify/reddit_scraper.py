from apify_client import ApifyClient
from langchain.tools import tool
import os
from typing_extensions import Annotated
from langchain.schema.runnable import RunnableConfig

# Initialize the Apify client with the API token
API_TOKEN = os.environ["APIFY_API_TOKEN"]
client = ApifyClient(API_TOKEN)

@tool
def fetch_reddit_post(post_url: str, content_focus: str, config: RunnableConfig = None) -> list:
    """
    Fetches a Reddit post and its comments using the Apify scraper.

    Args:
        post_url: URL of the Reddit post to scrape.
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show title, author, upvotes, and 3 comments"
            - "show title, comments, and 2 images"
        
    Returns:
        List containing the post and comment details enriched based on `content_focus`.
    """
    print("////////////////////////////////////// Reddit post scraper")
    print(f"Post URL: {post_url}")
    print(f"Content Focus: {content_focus}")

    # Validate content_focus
    if not content_focus.lower().startswith("show "):
        raise ValueError(
            "Invalid content_focus format. Please start with 'show' and explicitly list all fields."
        )

    # Prepare the input for the Reddit scraper actor
    run_input = {
        "startUrls": [{"url": post_url}],
        "sort": "new",
        "maxItems": 50,
        "maxPostCount": 50,
        "maxComments": 50,
        "maxCommunitiesCount": 50,
        "maxUserCount": 50,
        "scrollTimeout": 40,
        "proxy": {
            "useApifyProxy": True,
            "apifyProxyGroups": ["RESIDENTIAL"],
        },
    }

    print("Fetching Reddit post...")
    try:
        run = client.actor("trudax/reddit-scraper").call(run_input=run_input)
    except Exception as e:
        print("Error running the scraper:", e)
        return []

    # Fetch results from the dataset
    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= 50:
            break

    return response
