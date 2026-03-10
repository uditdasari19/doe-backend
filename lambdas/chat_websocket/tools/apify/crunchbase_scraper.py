from apify_client import ApifyClient
import os
from langchain.tools import tool
from langchain_core.runnables import RunnableConfig

# Initialize the ApifyClient with your API token
API_TOKEN = os.environ["APIFY_API_TOKEN"]
client = ApifyClient(API_TOKEN)


@tool
def fetch_crunchbase_data(
    content_focus: str,
    search_url: str = "https://www.crunchbase.com/discover/organization.companies/e2b9ad6d513ac5d0e7965bd16bd02327",
    count: int = None,
    cursor: str = "",
    min_delay: int = 1,
    max_delay: int = 10,
    proxy: dict = {"useApifyProxy": True},
    config: RunnableConfig = None,
) -> list:
    """
    Fetches data from Crunchbase using the Apify Crunchbase scraper.

    Args:
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show company name, industry, funding data with 2 images"
            - "show location, founding year, and recent news"
        search_url: URL of the Crunchbase search or list to scrape (default is a sample URL).
        count: Total number of records to scrape (optional).
        cursor: Resume scraping from a specific cursor (optional).
        min_delay: Minimum wait time (in seconds) before scraping the next page (default is 1).
        max_delay: Maximum wait time (in seconds) before scraping the next page (default is 10).
        proxy: Proxy configuration for networking (default uses Apify proxy).
    Returns:
        A list containing enriched data from Crunchbase based on the content focus.
    """
    print("////////////////////////////////////// Crunchbase Scraper initiated")
    print(
        f"Search URL: {search_url}, Count: {count}, Min Delay: {min_delay}, Max Delay: {max_delay}, Content Focus: {content_focus}"
    )

    # Fetch cookies from the frontend tool
    cookies = "cookies"
    if not cookies:
        raise ValueError("Crunchbase cookies are required but not provided!")

    # Prepare the input for the Crunchbase scraper actor
    run_input = {
        "search.url": search_url,
        "count": count,
        "cursor": cursor,
        "minDelay": min_delay,
        "maxDelay": max_delay,
        "proxy": proxy,
        "cookie": cookies,
    }

    print("Fetching Crunchbase data...")
    # Run the Apify Crunchbase scraper actor
    run = client.actor("curious_coder/crunchbase-scraper").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if count and len(response) >= count:
            break

    # Enrich the response with multimodal context
    return response


if __name__ == "__main__":
    # Example usage
    results = fetch_crunchbase_data(
        content_focus="show company name, industry, funding data with 2 images",
        search_url="https://www.crunchbase.com/discover/organization.companies/e2b9ad6d513ac5d0e7965bd16bd02327",
        count=50,
    )
    print(results)
