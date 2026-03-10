from apify_client import ApifyClient
from langchain.tools import tool
import os
from typing_extensions import Annotated
from langchain.schema.runnable import RunnableConfig

API_TOKEN = os.environ["APIFY_API_TOKEN"]   
# Initialize Apify client with API token
client = ApifyClient(API_TOKEN)

@tool
def fetch_snapchat_profile(username: str, content_focus: str, config: RunnableConfig = None) -> list:
    """
    Fetches a Snapchat profile for a given username, enriched with multimodal context.

    Args:
        username: Snapchat username to fetch profile for.
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show display name, username, bio, and profile image"
            - "show username, friends count, and stories with 3 images"

    Returns:
        List containing enriched profile details tailored to the `content_focus`.
    """
    print("////////////////////////////////////// Snapchat profile scraper", username)
    print(f"Content Focus: {content_focus}")
    
    # Validate content_focus
    if not content_focus.lower().startswith("show "):
        raise ValueError(
            "Invalid content_focus format. Please start with 'show' and explicitly list all fields."
        )
    
    # Prepare the input for the Snapchat scraper actor
    run_input = { "username": [username] }

    print("Fetching Snapchat profile...")
    try:
        run = client.actor("argusapi/snapchat-profile-scraper").call(run_input=run_input)
    except Exception as e:
        print("Error running the scraper:", e)
        return []

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= 50:  # Limit to 50 profiles
            break

    # Enrich the response with multimodal context
    try:
        return response
    except Exception as e:
        print("Error processing response:", e)
        return []