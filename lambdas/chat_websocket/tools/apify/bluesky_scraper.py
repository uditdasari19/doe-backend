import datetime
from apify_client import ApifyClient
from langchain.tools import tool
from typing_extensions import Annotated
import os

from langchain_core.runnables import RunnableConfig

# Get your Apify API token from environment variables
API_TOKEN = os.environ["APIFY_API_TOKEN"]

# Initialize Apify client with the API token
client = ApifyClient(API_TOKEN)


@tool
def fetch_bluesky_posts(
    content_focus: str,
    query: str = "bluesky",
    limit: int = 500,
    sort: str = "latest",
    since: str = None,
    until: str = None,
    lang: str = None,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches posts based on a query using the Apify Bluesky Posts scraper.

    Args:
        content_focus (str): IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show title, author, publication date, and summary"
            - "show full article content, references, author bio with 3 images"
            - "show key findings, methodology with 2 charts"
        query: The search query for posts (default is "bluesky").
        limit: Maximum number of items to scrape (default is 10000).
        sort: Sorting order for posts ("top" or "latest"; default is "latest").
        since: Fetch posts published on or after this date in string format (YYYY-MM-DD) (optional).
        until: Fetch posts published on or before this date in string format (YYYY-MM-DD) (optional).
        lang: Language of the posts (optional).
    Returns:
        A list containing scraped post data.
    """
    print("////////////////////////////////////// Bluesky Posts scraper initiated")
    print(
        f"Query: {query}, Limit: {limit}, Sort: {sort}, Since: {since}, Until: {until}, Language: {lang}"
    )

    # Prepare the input for the Bluesky Posts scraper actor
    run_input = {
        "query": query,
        "limit": limit,
        "sort": sort,
    }

    if since is not None:
        run_input["since"] = since
    if until is not None:
        run_input["until"] = until
    if lang is not None:
        run_input["lang"] = lang

    print("Fetching Bluesky posts...")
    run = client.actor("lexis-solutions/bluesky-posts-scraper").call(
        run_input=run_input
    )

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= limit:  # Stop fetching after reaching the max items
            break
    return response


@tool
def fetch_bluesky_users(
    content_focus: str,
    query: str = "bluesky",
    limit: int = 10000,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches users based on a query using the Apify Bluesky Users scraper.

    Args:
        content_focus (str): IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show title, author, publication date, and summary"
            - "show full article content, references, author bio with 3 images"
            - "show key findings, methodology with 2 charts"
        query: The search query for users (default is "bluesky").
        limit: Maximum number of items to scrape (default is 10000).

    Returns:
        A list containing scraped user data.
    """
    print("////////////////////////////////////// Bluesky Users scraper initiated")
    print(f"Query: {query}, Limit: {limit}")

    # Prepare the input for the Bluesky Users scraper actor
    run_input = {
        "query": query,
        "limit": limit,
        "proxyConfiguration": {"useApifyProxy": True, "apifyProxyGroups": []},
    }

    print("Fetching Bluesky users...")
    run = client.actor("lexis-solutions/bluesky-users-scraper").call(
        run_input=run_input
    )

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= limit:  # Stop fetching after reaching the max items
            break
    return response
