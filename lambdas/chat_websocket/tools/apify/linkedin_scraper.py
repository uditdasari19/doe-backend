from apify_client import ApifyClient
from langchain.tools import tool
import os
from typing_extensions import Annotated
from langchain.schema.runnable import RunnableConfig

API_TOKEN = os.environ["APIFY_API_TOKEN"]
# Initialize Apify client with API token
client = ApifyClient(API_TOKEN)


# Fetch cookies from the frontend tool
cookies = "cookies"
if not cookies:
    raise ValueError("LinkedIn cookies are required but not provided!")


@tool
def fetch_linkedin_profile(
    content_focus: str,
    url: str,
    proxy_country: str = "US",
    config: RunnableConfig = None,
) -> list:
    """Fetches a LinkedIn profile given a URL, enriched with content focus.

    Args:
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            Format: "show [explicitly list all fields needed] with [number of] [media type]"
        url: URL of the LinkedIn profile to scrape.
        proxy_country: Country to configure the Apify proxy for (default is "US").

    Returns:
        List containing enriched profile data.
    """

    run_input = {
        "cookie": cookies,
        "urls": [url],
        "minDelay": 15,
        "maxDelay": 60,
        "proxy": {
            "useApifyProxy": True,
            "apifyProxyCountry": proxy_country,
        },
    }

    print("Fetching LinkedIn profile...")
    run = client.actor("curious_coder/linkedin-profile-scraper").call(
        run_input=run_input
    )

    results = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        results.append(item)

    return results


@tool
def fetch_linkedin_post(
    content_focus: str,
    url: str,
    proxy_country: str = "US",
    config: RunnableConfig = None,
) -> list:
    """Fetches a LinkedIn post given a URL, enriched with content focus.

    Args:
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            Format: "show [explicitly list all fields needed] with [number of] [media type]"
        url: URL of the LinkedIn post to scrape.
        proxy_country: Country to configure the Apify proxy for (default is "US").

    Returns:
        List containing enriched post data.
    """
    run_input = {
        "cookie": cookies,
        "urls": [url],
        "minDelay": 15,
        "maxDelay": 60,
        "proxy": {
            "useApifyProxy": True,
            "apifyProxyCountry": proxy_country,
        },
    }

    print("Fetching LinkedIn post...")
    run = client.actor("curious_coder/linkedin-post-search-scraper").call(
        run_input=run_input
    )

    results = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        results.append(item)

    return results


@tool
def fetch_linkedin_jobs(
    content_focus: str,
    search_url: str,
    proxy_country: str = "US",
    config: RunnableConfig = None,
) -> list:
    """Fetches LinkedIn jobs given a search URL, enriched with content focus.

    Args:
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            Format: "show [explicitly list all fields needed] with [number of] [media type]"
        search_url: LinkedIn jobs search URL to scrape.
        proxy_country: Country to configure the Apify proxy for (default is "US").

    Returns:
        List containing enriched jobs data.
    """
    run_input = {
        "cookies": cookies,
        "searchUrl": [search_url],
        "minDelay": 15,
        "maxDelay": 60,
        "proxy": {
            "useApifyProxy": True,
            "apifyProxyCountry": proxy_country,
        },
    }

    print("Fetching LinkedIn jobs...")
    run = client.actor("curious_coder/linkedin-jobs-search-scraper").call(
        run_input=run_input
    )

    results = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        results.append(item)

    return results


@tool
def fetch_linkedin_sales_navigator(
    content_focus: str,
    search_url: str,
    proxy_country: str = "US",
    config: RunnableConfig = None,
) -> list:
    """Fetches LinkedIn Sales Navigator results given a search URL, enriched with content focus.

    Args:
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            Format: "show [explicitly list all fields needed] with [number of] [media type]"
        search_url: LinkedIn Sales Navigator search URL to scrape.
        proxy_country: Country to configure the Apify proxy for (default is "US").

    Returns:
        List containing enriched search results.
    """
    run_input = {
        "cookie": cookies,
        "searchUrl": [search_url],
        "minDelay": 15,
        "maxDelay": 60,
        "proxy": {
            "useApifyProxy": True,
            "apifyProxyCountry": proxy_country,
        },
    }

    print("Fetching LinkedIn Sales Navigator results...")
    run = client.actor("curious_coder/linkedin-sales-navigator-search-scraper").call(
        run_input=run_input
    )

    results = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        results.append(item)

    return results
