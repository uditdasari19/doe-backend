from apify_client import ApifyClient
from langchain.tools import tool
import os
from langchain.schema.runnable import RunnableConfig
from typing_extensions import Annotated

# Get your Apify API token from environment variables
API_TOKEN = os.environ["APIFY_API_TOKEN"]

# Initialize Apify client with the API token
client = ApifyClient("apify_api_9e9ocHRvd2GvEuUnQma64lBVyw3NTJ3E8Azf")


# @tool
def fetch_upwork_jobs(
    content_focus: str,
    search_queries: list = ["full stack developer"],
    client_locations: list = None,
    max_results: int = 50,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches job postings from UpWork using the Apify UpWork scraper.

    Args:
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show job title, client location, budget, and skills with 2 images"
            - "show job description, client rating, and proposal requirements with 1 video"
        search_queries: A list of job keywords to search for (default is ["full stack developer"]).
        client_locations: A list of client locations to filter by (optional).
        max_results: The maximum number of results to scrape (default is 50).

    Returns:
        A list containing enriched job postings from UpWork based on the content focus.
    """
    print("////////////////////////////////////// UpWork scraper initiated")
    print(
        f"Search Queries: {search_queries}, Client Locations: {client_locations}, Max Results: {max_results}"
    )

    # Prepare the input for the UpWork scraper actor
    run_input = {
        "searchQueries": search_queries,  # Job keywords
        "clientLocations": client_locations or [],  # Optional client location filter
        "maxResults": max_results,  # Maximum number of results
        "proxyConfiguration": {
            "apifyProxyGroups": ["RESIDENTIAL"]  # Use Apify's residential proxies
        },
    }

    print("Fetching UpWork jobs...")
    run = client.actor("jupri/upwork").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= max_results:  # Stop fetching after reaching the max results
            break

    # Enrich the response with multimodal context
    return response
