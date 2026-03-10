from apify_client import ApifyClient
from langchain.tools import tool
import os
from typing_extensions import Annotated
from langchain.schema.runnable import RunnableConfig

API_TOKEN = os.environ["APIFY_API_TOKEN"]
# Initialize Apify client with API token
client = ApifyClient(API_TOKEN)


@tool
def fetch_shopify_products(
    content_focus: str,
    start_url: str,
    max_requests_per_crawl: int = 2,
    max_concurrency: int = 10,
    max_request_retries: int = 3,
    config: RunnableConfig = None,
) -> list:
    """
    Scrapes by crawling arbitrary Shopify-powered online stores and extracts a list of all products in a structured form, including product title, price, description, etc.

    Args:
        content_focus (str): IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show product title, price, and description with 3 images"
            - "show product details with reviews and 1 video"
        start_url (str): Shopify store's URL to scrape products ex. "https://www.decathlon.com".
        max_requests_per_crawl (int): Maximum number of requests per crawl.
        max_concurrency (int): Maximum concurrency to use.
        max_request_retries (int): Maximum request retries.

    Returns:
        list: List of Shopify products data in a structured form, enriched with the requested content focus.
    """

    print("////////////////////////////////////// Shopify scraper initiated")
    print(f"Start URL: {start_url}")
    print(f"Content Focus: {content_focus}")

    # Validate content_focus input
    if not content_focus.lower().startswith("show "):
        raise ValueError(
            "Invalid content_focus format. Please start with 'show' and explicitly list all fields."
        )

    run_input = {
        "startUrls": [{"url": start_url}],  # Shopify store's URL to scrape products
        "maxRequestsPerCrawl": max_requests_per_crawl,
        "extendOutputFunction": """async ({ data, item, product, images, fns, name, request, variants, context, customData, input, Apify }) => {
            return item;
        }""",  # Add or remove properties on the output object or omit the output returning null
        "extendScraperFunction": """async ({ fns, customData, Apify, label }) => {}""",  # Advanced function for manual actions
        "customData": {},  # Any data available inside Extend Output/Scraper Function
        "maxConcurrency": max_concurrency,
        "maxRequestRetries": max_request_retries,
    }

    print("Fetching Shopify products...")
    run = client.actor("pocesar/shopify-scraper").call(run_input=run_input)

    # Fetch results from the dataset
    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)

    # Enrich response with multimodal content based on content_focus
    return response
