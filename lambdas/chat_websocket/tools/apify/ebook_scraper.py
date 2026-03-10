from apify_client import ApifyClient
import os
from langchain.tools import tool
from typing_extensions import Annotated
from langchain.schema.runnable import RunnableConfig

# Initialize the ApifyClient with your API token
API_TOKEN = os.environ["APIFY_API_TOKEN"]
client = ApifyClient(API_TOKEN)

@tool
def fetch_ebook_data(
    content_focus: str,
    search: str = None,
    language: str = "none",
    start_urls: list = None,
    max_items: int = None,
    extend_output_function: str = "($) => { return {} }",
    proxy_config: dict = {"useApifyProxy": True},
    config: RunnableConfig = None,
) -> list:
    """
    Fetches book data from Gutenberg.org using the Apify Gutenberg scraper. Gutenberg primarily offers older books that are in the public domain, focusing on works published before 1923. This includes classic literature, historical documents, and other culturally significant texts. However, the collection also features some more recent works for which authors or publishers have granted permission for free distribution. These contemporary additions are less common but provide a selection of newer literature alongside the extensive archive of older publications.

    Args:
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show title, author, publication date, and summary"
            - "show full book content, genres with 3 images"
        search: Keyword to search in Gutenberg.org (optional).
        language: Language filter for the results (default is "none").
        start_urls: URLs to start the crawl, such as categories or book detail pages (optional).
        max_items: Maximum number of items to fetch (optional).
        extend_output_function: Custom JavaScript function for extending the output (optional).
        proxy_config: Proxy configuration for the scraper (default uses Apify proxy).
    Returns:
        A list containing enriched book data from Gutenberg.org.
    """
    print("////////////////////////////////////// Gutenberg Scraper initiated")
    print(f"Search: {search}, Language: {language}, Max Items: {max_items}")

    # Prepare the input for the Gutenberg scraper actor
    run_input = {
        "search": search,
        "language": language,
        "startUrls": start_urls,
        "maxItems": max_items,
        "extendOutputFunction": extend_output_function,
        "proxyConfig": proxy_config,
    }

    # Remove unused keys
    run_input = {k: v for k, v in run_input.items() if v is not None}

    print("Fetching data from Gutenberg.org...")
    # Run the Apify Gutenberg scraper actor
    run = client.actor("epctex/gutenberg-scraper").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)

    # Enrich the response with multimodal context
    return response


if __name__ == "__main__":
    # Example usage
    results = fetch_ebook_data(
        content_focus="show title, author, and summary with 2 images",
        search="book",
        language="en",
        start_urls=[
            {"url": "https://www.gutenberg.org/browse/recent/last7"},
            {"url": "https://www.gutenberg.org/browse/titles/h"},
        ],
        max_items=5
    )
    print(results)
