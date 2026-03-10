from typing_extensions import Annotated
from apify_client import ApifyClient
from langchain.tools import tool
import os
from langchain_core.runnables import RunnableConfig

# Get your Apify API token from environment variables
API_TOKEN = os.environ["APIFY_API_TOKEN"]

# Initialize Apify client with the API token
client = ApifyClient(API_TOKEN)


@tool
def fetch_aliexpress_data(
    content_focus: str,
    start_urls: list = None,
    max_items: int = 10,
    search_terms: list = None,
    search_in_subcategories: bool = True,
    language: str = "en_US",
    ship_to: str = "US",
    currency: str = "USD",
    include_description: bool = True,
    max_feedbacks: int = 0,
    max_questions: int = 0,
    proxy: dict = {"useApifyProxy": True},
    extend_output_function: str = "($) => { return {} }",
    config: RunnableConfig = None,
) -> list:
    """
    Fetches product and category data from AliExpress using the Apify AliExpress scraper.

    Args:
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show product name, price, and ratings with 3 images"
            - "show seller details, shipping information, and reviews with 2 videos"
        start_urls: List of URLs to start scraping from (default is None).
        max_items: Maximum number of items to scrape (default is 10).
        search_terms: List of search terms for full-text search (optional).
        search_in_subcategories: Whether to include subcategories in the scraping (default is True).
        language: Language for the scraping session (default is "en_US").
        ship_to: Country for shipping (default is "US").
        currency: Currency for prices (default is "USD").
        include_description: Include product descriptions (default is True).
        max_feedbacks: Maximum number of feedback entries to scrape (default is 0).
        max_questions: Maximum number of Q&A entries to scrape (default is 0).
        proxy: Proxy configuration (default uses Apify Proxy).
        extend_output_function: Custom function to extend output data (default returns empty object).
    Returns:
        A list of enriched product or category data tailored to the `content_focus`.
    """
    print("////////////////////////////////////// AliExpress Scraper initiated")
    print(
        f"Start URLs: {start_urls}, Search Terms: {search_terms}, Max Items: {max_items}, Language: {language}, Ship To: {ship_to}"
    )

    # Prepare the input for the AliExpress scraper actor
    run_input = {
        "startUrls": [{"url": url} for url in start_urls] if start_urls else [],
        "maxItems": max_items,
        "searchTerms": search_terms or [],
        "searchInSubcategories": search_in_subcategories,
        "language": language,
        "shipTo": ship_to,
        "currency": currency,
        "includeDescription": include_description,
        "maxFeedbacks": max_feedbacks,
        "maxQuestions": max_questions,
        "proxy": proxy,
        "extendOutputFunction": extend_output_function,
    }

    print("Fetching AliExpress data...")
    run = client.actor("epctex/aliexpress-scraper").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= max_items:  # Stop fetching after reaching the limit
            break
    return response
