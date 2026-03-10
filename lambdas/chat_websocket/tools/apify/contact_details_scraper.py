from apify_client import ApifyClient
from langchain.tools import tool
from langchain_core.runnables import RunnableConfig
import os
from typing_extensions import Annotated

# Get your Apify API token from environment variables
API_TOKEN = os.environ["APIFY_API_TOKEN"]

# Initialize Apify client with API token
client = ApifyClient(API_TOKEN)


@tool
def fetch_contact_details(
    url: str,
    content_focus: str = None,
    config: RunnableConfig = None,
) -> list:
    """
    Scrapes contact details from a given URL using Apify.

    Args:
        url: The website URL to scrape contact details from.
        content_focus: Specific information to focus on when processing the response.
            Example: "show email addresses and phone numbers"
    Returns:
        A list of contact details found on the website (maximum 3 results), tailored to `content_focus`.
    """
    print("////////////////////////////////////// Contact details scraper")
    print(f"URL: {url}")
    print(f"Content Focus: {content_focus}")

    # Prepare the input for the contact info scraper
    run_input = {
        "startUrls": [{"url": url}],
        "maxRequestsPerStartUrl": 20,
        "maxDepth": 5,
        "maxRequests": 20,
    }

    print("Fetching contact details...")
    try:
        run = client.actor("vdrmota/contact-info-scraper").call(run_input=run_input)
    except Exception as e:
        print("Error running the scraper:", e)
        return []

    # Fetch results from the dataset
    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= 20:
            break

    return response
