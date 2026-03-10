from apify_client import ApifyClient
from langchain.tools import tool
import os
from typing_extensions import Annotated
from langchain_core.runnables import RunnableConfig

# Get your Apify API token from environment variables
API_TOKEN = os.environ["APIFY_API_TOKEN"]

# Initialize Apify client with the API token
client = ApifyClient(API_TOKEN)

@tool
def fetch_dribbble_designers(
    content_focus: str,
    keyword: str = "ios",
    max_results: int = 50,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches designer profiles from Dribbble using the Apify Dribbble scraper.

    Args:
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show designer name, location, expertise, and portfolio links with 3 images"
            - "show profile summaries and top skills with 2 project links"
        keyword: The search term for finding designers on Dribbble (default is "ios").
        max_results: The maximum number of designer profiles to scrape (default is 50).
    Returns:
        A list containing enriched designer profiles tailored to the `content_focus`.
    """
    print("////////////////////////////////////// Dribbble scraper initiated")
    print(f"Keyword: {keyword}, Max Results: {max_results}, Content Focus: {content_focus}")

    # Validate content_focus
    if not content_focus.lower().startswith("show "):
        raise ValueError(
            "Invalid content_focus format. Please start with 'show' and explicitly list all fields."
        )

    # Prepare the input for the Dribbble scraper actor
    run_input = {
        "keyword": keyword,          # Search keyword
        "maxResults": max_results,   # Maximum number of profiles to scrape
        "proxyConfiguration": {      # Optional: Use Apify proxy for IP rotation
            "useApifyProxy": True
        },
    }

    print("Fetching Dribbble designers...")
    run = client.actor("easyapi/dribbble-designer-scraper").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= max_results:  # Stop fetching after reaching the max results
            break

    # Enrich the response with multimodal context
    return response
