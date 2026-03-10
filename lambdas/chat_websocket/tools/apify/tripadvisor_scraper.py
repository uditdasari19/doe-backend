from apify_client import ApifyClient
from langchain.tools import tool
import os
from typing_extensions import Annotated
from langchain.schema.runnable import RunnableConfig

API_TOKEN = os.environ["APIFY_API_TOKEN"]
# Initialize Apify client with API token
client = ApifyClient(API_TOKEN)


@tool
def fetch_tripadvisor_listings(
    content_focus: str,
    location: str,
    currency: str = "USD",
    config: RunnableConfig = None,
) -> list:
    """
    Fetches TripAdvisor listings for a given location.

    Args:
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show listing name, price, and rating with 3 images"
            - "show hotel details, reviews, and location map with 1 video"
        location: Location to search for listings.
        currency: Currency for prices (default is USD).

    Returns:
        A list containing enriched TripAdvisor listings data tailored to the `content_focus`.
    """
    run_input = {
        "query": location,
        "maxItemsPerQuery": 50,  # Limit to 50 results
        "language": "en",
        "currency": currency,
        "locationFullName": location,
    }

    print(
        "////////////////////////////////////// TripAdvisor listings scraper", location
    )
    try:
        run = client.actor("maxcopell/tripadvisor").call(run_input=run_input)
    except Exception as e:
        print("Error running the scraper:", e)
        return []

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= 50:  # Ensure we only return max 50 items
            break

    # Enrich the response with multimodal context
    return response
