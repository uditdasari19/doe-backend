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
def fetch_news_articles(
    content_focus: str,
    categories: list = ["all"],
    date_range: str = "today",
    max_articles: int = 50,
    api_mode: bool = False,
    excluded_publishers: str = None,
    allowed_publishers: str = None,
    use_apify_proxy: bool = False,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches news articles using the Ultimate News Scraper on Apify.

    Args:
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show title, author, publication date, and summary"
            - "show headline, content, and images with 3 images"
        categories: List of categories to scrape news from (default is ["all"]).
        date_range: Date range for articles to scrape (default is "today").
        max_articles: Maximum number of articles to scrape (default is 50).
        api_mode: If True, returns HTML tags instead of plain text (default is False).
        excluded_publishers: Comma-separated publishers to exclude (optional).
        allowed_publishers: Comma-separated publishers to allow (optional).
        use_apify_proxy: Whether to use Apify's proxy service (default is False).

    Returns:
        A list containing enriched and tailored news articles.
    """
    print("////////////////////////////////////// Ultimate News Scraper initiated")
    print(
        f"Categories: {categories}, Date Range: {date_range}, Max Articles: {max_articles}"
    )

    # Prepare the input for the Ultimate News Scraper actor
    run_input = {
        "categories": categories,
        "dateRange": date_range,
        "maxArticles": max_articles,
        "APIMode": api_mode,
        "excludedPublishers": excluded_publishers,
        "allowedPublishers": allowed_publishers,
        "proxyConfiguration": {"useApifyProxy": use_apify_proxy},
    }

    # Remove unused keys
    run_input = {k: v for k, v in run_input.items() if v is not None}

    print("Fetching news articles...")
    # Run the Ultimate News Scraper actor
    run = client.actor("glitch_404/ultimate-news-scraper").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if (
            len(response) >= max_articles
        ):  # Stop fetching after reaching the max articles
            break

    # Enrich the response with multimodal context
    return response
