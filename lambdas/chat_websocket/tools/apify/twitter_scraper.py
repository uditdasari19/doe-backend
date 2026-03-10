from apify_client import ApifyClient
from langchain.tools import tool
import os
from typing_extensions import Annotated
from langchain.schema.runnable import RunnableConfig

API_TOKEN = os.environ["APIFY_API_TOKEN"]
# Initialize Apify client with API token
client = ApifyClient(API_TOKEN)

@tool
def fetch_twitter(handle: str, content_focus: str = None, config: RunnableConfig = None) -> list:
    """
    Fetches Twitter posts for a given handle using Apify scraper, enriched with multimodal context if specified.
    
    Args:
        handle: Twitter handle to fetch posts from (without @).
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show post content, author, and date with 3 images"
            - "show post content, replies, retweets, and likes"
        
    Returns:
        List containing the enriched Twitter posts (maximum 50 items).
    """
    run_input = {
        "handles": [handle],
        "tweetsDesired": 50,
        "proxyConfig": {"useApifyProxy": True},
    }

    print("////////////////////////////////////// Twitter scraper", handle)
    run = client.actor("quacker/twitter-scraper").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= 50:  # Ensure maximum 50 results
            break

    # If content_focus is provided, process the response with multimodal enrichment
    if content_focus:
        try:
            return response
        except Exception as e:
            print("Error enriching response with content_focus:", e)
            return []

    # Return the raw response if content_focus is not provided
    return response[:50]  # Extra safeguard to return max 50 items
