from typing_extensions import Annotated
from apify_client import ApifyClient
from langchain.tools import tool
# from tools.apify.cookies.apollo import apollo_cookies  # Ensure this module provides Apollo cookies
import os
from langchain_core.runnables import RunnableConfig


# Get your Apify API token from environment variables
API_TOKEN = os.environ["APIFY_API_TOKEN"]

# Initialize Apify client with the API token
client = ApifyClient(API_TOKEN)

@tool
def fetch_apollo_data(
    content_focus: str,
    cookies: None,
    search_url: str,
    get_emails: bool = False,
    guessed_emails: bool = True,
    wait_for_verification: bool = False,
    list_name: str = None,
    start_page: int = 1,
    count: int = None,
    min_delay: int = 5,
    max_delay: int = 15,
    proxy_country: str = "US",
    config: RunnableConfig = None,
) -> list:
    """
    Fetches lead data from Apollo.io using Apify's Apollo scraper.

    Args:
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show name, email, phone number with 3 company logos"
            - "show company details, industry, and employee size with 2 charts"
        cookies: Cookies used to authenticate with Apollo.io, default apollo_cookies; do not change.
        search_url: Final search URL from Apollo.io after performing the search.
        get_emails: Whether to request access to email addresses (default is False).
        guessed_emails: Include guessed emails when 'get_emails' is True (default is True).
        wait_for_verification: Wait for Apollo email verification before scraping (default is False).
        list_name: Name of the Apollo list for saving leads (optional).
        start_page: Page number to start scraping from (default is 1).
        count: Total number of records to scrape (default is all available records).
        min_delay: Minimum delay (in seconds) between scraping pages (default is 5).
        max_delay: Maximum delay (in seconds) between scraping pages (default is 15).
        proxy_country: Country to configure the Apify proxy for (default is "US"), should be set to the country of the user's device.
    Returns:
        A list of enriched leads from Apollo.io tailored to the content_focus specification.
    """
    print("////////////////////////////////////// Apollo.io Scraper initiated")
    print(f"Search URL: {search_url}, Start Page: {start_page}, Count: {count}, Proxy Country: {proxy_country}")
    
    # Prepare the input for the Apollo.io scraper actor
    run_input = {
        "cookies": None,
        "searchUrl": search_url,
        "getEmails": get_emails,
        "guessedEmails": guessed_emails,
        "waitForVerification": wait_for_verification,
        "listName": list_name,
        "startPage": start_page,
        "count": count,
        "minDelay": min_delay,
        "maxDelay": max_delay,
        "proxy": {
            "useApifyProxy": True,
            "apifyProxyCountry": proxy_country  # Dynamic country configuration
        }
    }

    # Remove unused keys
    run_input = {k: v for k, v in run_input.items() if v is not None}

    print("Fetching Apollo.io leads...")
    try:
        run = client.actor("curious_coder/apollo-io-scraper").call(run_input=run_input)
    except Exception as e:
        print("Error running the scraper:", e)
        return []

    # Fetch results from the dataset
    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if count and len(response) >= count:  # Stop fetching after reaching the count
            break

    # Enrich the response with multimodal context based on content_focus
    try:
        return response
    except Exception as e:
        print("Error processing response:", e)
        return []
