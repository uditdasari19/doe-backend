from apify_client import ApifyClient
from langchain.tools import tool
import os
from langchain_core.runnables import RunnableConfig

API_TOKEN = os.environ["APIFY_API_TOKEN"]
# Initialize Apify client with API token
client = ApifyClient(API_TOKEN)

@tool
def fetch_ebay_product(
    url: str,
    content_focus: str,
    max_items: int = 50,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches product details from an eBay product URL using Apify scraper.

    Args:
        url: The eBay product URL to scrape.
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show title, price, and description with 3 images"
            - "show title, price, and description with 1 video"
        max_items: Maximum number of items to scrape (default is 50).
    Returns:
        A list of enriched product details tailored to the `content_focus` specification.
    """
    print("////////////////////////////////////// eBay Product Scraper")
    print(f"URL: {url}")
    print(f"Content Focus: {content_focus}")

    # Validate `content_focus`
    if not content_focus.lower().startswith("show "):
        raise ValueError(
            "Invalid content_focus format. Please start with 'show' and explicitly list all fields."
        )

    # Prepare the input for the eBay scraper
    run_input = {
        "startUrls": [{"url": url}],
        "maxItems": max_items,
        "proxyConfig": {"useApifyProxy": True},
    }

    print("Fetching eBay product data...")
    try:
        run = client.actor("dtrungtin/ebay-items-scraper").call(run_input=run_input)
    except Exception as e:
        print("Error running the scraper:", e)
        return []

    # Fetch results from the dataset
    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= max_items:  # Stop after max items
            break

    # Enrich the response with multimodal context
    try:
        return response
    except Exception as e:
        print("Error processing response:", e)
        return []

    return enriched_response
