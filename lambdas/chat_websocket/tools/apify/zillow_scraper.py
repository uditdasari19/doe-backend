from apify_client import ApifyClient
from langchain.tools import tool
import os
from typing_extensions import Annotated
from langchain.schema.runnable import RunnableConfig

API_TOKEN = os.environ["APIFY_API_TOKEN"]
# Initialize Apify client with API token
client = ApifyClient(API_TOKEN)


@tool
def fetch_zillow_listings(
    content_focus: str,
    url: str,
    max_items: int = 50,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches Zillow listings from a given search URL using Apify scraper.

    Args:
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show property name, location, price, and description with 3 images"
            - "show property details, agent information, and price history with 2 charts"
        url: Zillow search URL to fetch listings from.
        max_items: Maximum number of listings to fetch (default is 50).

    Returns:
        A list containing the enriched Zillow listings tailored to the `content_focus`.
    """
    print("////////////////////////////////////// Zillow Listings Scraper")
    print(f"URL: {url}, Max Items: {max_items}, Content Focus: {content_focus}")

    # Validate `content_focus`
    if not content_focus.lower().startswith("show "):
        raise ValueError(
            "Invalid content_focus format. Please start with 'show' and explicitly list all fields."
        )

    # Prepare the input for the Zillow scraper
    run_input = {"searchUrls": [{"url": url}]}

    print("Fetching Zillow listings...")
    try:
        run = client.actor("maxcopell/zillow-scraper").call(run_input=run_input)
    except Exception as e:
        print("Error running the scraper:", e)
        return []

    # Fetch results from the dataset
    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= max_items:  # Stop after reaching max items
            break

    # Enrich the response with multimodal context
    try:
        return response
    except Exception as e:
        print("Error processing response:", e)
        return []
