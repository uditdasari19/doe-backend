from typing_extensions import Annotated
from apify_client import ApifyClient
from langchain.tools import tool
from langchain_core.runnables import RunnableConfig
import os


API_TOKEN = os.environ["APIFY_API_TOKEN"]
# Initialize Apify client with API token
client = ApifyClient(API_TOKEN)


@tool
def fetch_airbnb_listings(
    location: str,
    content_focus: str,
    limit: int = 3,
    config: RunnableConfig = None,
) -> list:
    """Fetches Airbnb listings for a specific location.

    Args:
        location (str): The location to search for Airbnb listings
        content_focus (str): IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show title, author, publication date, and summary"
            - "show full article content, references, author bio with 3 images"
            - "show key findings, methodology with 2 charts"
        limit (int, optional): Maximum number of listings to return (max: 5). Defaults to 3.
    Returns:
        list: A list of Airbnb listings for the specified location (max 5 results)
    """
    limit = min(limit, 5)  # Ensure limit doesn't exceed 5

    print("////////////////////////////////////// Airbnb scraper", location)
    run_input = {"locationQueries": [location]}

    print("Fetching Airbnb listings... with location:", location)
    run = client.actor("tri_angle/airbnb-scraper").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= limit:
            break

    return response
