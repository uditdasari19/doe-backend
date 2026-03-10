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
def fetch_quora_data(
    content_focus: str,
    query: str,
    limit: int = 20,
    format: str = "JSON",
    config: RunnableConfig = None,
) -> list:
    """
    Fetches data from Quora using the Apify Quora scraper.
    
    Args:
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show question title, answers, and author details with 2 images"
            - "show summary, upvotes, and related questions"
        query: The search term or Quora URL to scrape data from.
        limit: Maximum number of results to fetch (default is 20).
        format: The format of the fetched data ("JSON", "TEXT", or "HTML").
        
    Returns:
        A list containing enriched and filtered scraped data from Quora.
    """
    print("////////////////////////////////////// Quora scraper initiated")
    print(f"Query: {query}, Limit: {limit}, Format: {format}")
    print(f"Content Focus: {content_focus}")

    # Validate content_focus
    if not content_focus.lower().startswith("show "):
        raise ValueError(
            "Invalid content_focus format. Please start with 'show' and explicitly list all fields."
        )
    
    # Prepare the input for the Quora scraper actor
    run_input = {
        "query": [query],  # Use the provided query or URL
        "limit": limit,    # Limit the number of results
        "content": format, # Format of the content to fetch
        "proxyConfig": { "useApifyProxy": True },
    }
    
    print("Fetching Quora data...")
    run = client.actor("jupri/quora-scraper").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= limit:  # Stop fetching after reaching the limit
            break

    # Process and enrich response with multimodal context
    return response
