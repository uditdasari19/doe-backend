from apify_client import ApifyClient
import os
from langchain.tools import tool
from typing_extensions import Annotated
from langchain.schema.runnable import RunnableConfig

# Initialize the ApifyClient with your API token
API_TOKEN = os.environ["APIFY_API_TOKEN"]
client = ApifyClient(API_TOKEN)

@tool
def fetch_indeed_jobs(
    content_focus: str,
    position: str = None,
    country: str = "US",
    location: str = None,
    max_items: int = 20,
    start_urls: list = None,
    max_items_per_url: int = None,
    save_only_unique_items: bool = True,
    follow_apply_redirects: bool = False,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches job postings from Indeed using the Apify Indeed scraper.

    Args:
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show job title, company name, location, and salary"
            - "show job description, required skills, and 2 images"
        position: Job title or keywords for search (optional, disabled if start_urls is used).
        country: Country code for the job search (default is "US").
        location: City, zip code, or locality for job search (optional).
        max_items: Total number of job postings to scrape (optional, default is 20).
        start_urls: List of Indeed URLs for scraping (disables position search).
        max_items_per_url: Maximum number of job postings to scrape per URL (optional).
        save_only_unique_items: If true, only unique job postings will be saved (default is True).
        follow_apply_redirects: If true, follow redirects for the external apply link (default is False).

    Returns:
        A list containing enriched job postings based on content_focus.
    """
    print("////////////////////////////////////// Indeed Scraper initiated")
    print(f"Position: {position}, Country: {country}, Location: {location}, Max Items: {max_items}")
    print(f"Content Focus: {content_focus}")

    # Validate content_focus
    if not content_focus.lower().startswith("show "):
        raise ValueError(
            "Invalid content_focus format. Please start with 'show' and explicitly list all fields."
        )

    # Prepare the input for the Indeed scraper actor
    run_input = {
        "position": position,
        "country": country,
        "location": location,
        "maxItems": max_items,
        "startUrls": start_urls,
        "maxItemsPerSearch": max_items_per_url,
        "saveOnlyUniqueItems": save_only_unique_items,
        "followApplyRedirects": follow_apply_redirects,
    }

    # Remove unused keys
    run_input = {k: v for k, v in run_input.items() if v is not None}

    print("Fetching job postings from Indeed...")
    # Run the Apify Indeed scraper actor
    run = client.actor("misceres/indeed-scraper").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if max_items and len(response) >= max_items:  # Stop after reaching max_items
            break

    # Enrich the response with multimodal context
    return response


if __name__ == "__main__":
    # Example usage
    results = fetch_indeed_jobs(
        content_focus="show job title, company name, location, and salary",
        position="web developer",
        country="US",
        location="San Francisco",
        max_items=50,
        save_only_unique_items=True,
        follow_apply_redirects=False,
    )
    print(results)
