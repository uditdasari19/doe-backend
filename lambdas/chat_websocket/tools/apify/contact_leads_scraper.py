from apify_client import ApifyClient
import os
from langchain.tools import tool
from langchain_core.runnables import RunnableConfig

# Initialize the ApifyClient with your API token
API_TOKEN = os.environ["APIFY_API_TOKEN"]
client = ApifyClient(API_TOKEN)


@tool
def fetch_social_media_leads(
    start_urls: list = [{"url": "https://apify.com"}],
    content_focus: str = None,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches social media leads data from specified web pages using the Apify Social Media Leads Analyzer scraper.

    Args:
        start_urls: A list of web pages to start crawling (required).
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed]"

            Examples:
            - "show social media links, follower counts, and engagement stats"
            - "show Facebook pages, Instagram profiles, and Twitter handles"
    Returns:
        A list containing scraped and filtered social media leads data based on the `content_focus`.
    """
    print(
        "////////////////////////////////////// Social Media Leads Analyzer initiated"
    )
    print(f"Start URLs: {start_urls}")
    print(f"Content Focus: {content_focus}")

    # Prepare the input for the Social Media Leads Analyzer scraper actor
    run_input = {
        "startUrls": start_urls,
    }

    print("Fetching social media leads data...")
    # Run the Apify Social Media Leads Analyzer scraper actor
    run = client.actor("apify/social-media-leads-analyzer").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)

    return response


if __name__ == "__main__":
    # Example usage
    results = fetch_social_media_leads(
        start_urls=[{"url": "https://apify.com"}, {"url": "https://example.com"}],
        content_focus="show social media links, follower counts, and engagement stats",
    )
    print(results)
