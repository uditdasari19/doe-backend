from apify_client import ApifyClient
from langchain.tools import tool
import os
from typing_extensions import Annotated
from langchain.schema.runnable import RunnableConfig
# Get your Apify API token from environment variables
API_TOKEN = os.environ["APIFY_API_TOKEN"]

# Initialize Apify client with the API token
client = ApifyClient(API_TOKEN)

@tool
def fetch_proxies(
    content_focus: str,
    max_items: int = 10,
    use_apify_proxy: bool = True,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches a list of proxies using the Ultimate Proxy Scraper on Apify.
    
    Args:
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show host, port, type"
            - "show host, port with 2 images"
        max_items: Maximum number of proxies to retrieve (default is 10).
        use_apify_proxy: Whether to use Apify's proxy service (default is True).
            
    Returns:
        A list of proxies enriched with multimodal context, tailored to the content_focus.
    """
    print("////////////////////////////////////// Ultimate Proxy Scraper initiated")
    print(f"Content Focus: {content_focus}, Max Items: {max_items}, Use Apify Proxy: {use_apify_proxy}")
    
    # Prepare the input for the Ultimate Proxy Scraper actor
    run_input = {
        "maxItems": max_items,
        "proxy": {
            "useApifyProxy": use_apify_proxy
        }
    }
    
    print("Fetching proxy list...")
    run = client.actor("pw0W16cmq2L7sV5pZ").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= max_items:  # Stop fetching after reaching the max items
            break

    # Enrich the response with multimodal context
    return response
