import os
from apify_client import ApifyClient
from langchain.tools import tool
from typing_extensions import Annotated
from langchain.schema.runnable import RunnableConfig

# Initialize Apify client with API token
API_TOKEN = os.environ["APIFY_API_TOKEN"]
client = ApifyClient(API_TOKEN)


@tool
def fetch_github_users(
    content_focus: str,
    start_urls: list = [
        {"url": "https://github.com/dtrungtin/actor-allrecipes-scraper"}
    ],
    proxy_config: dict = {"useApifyProxy": True},
    config: RunnableConfig = None,
) -> list:
    """
    Fetches user data from GitHub repositories using the Apify GitHub Users scraper.

    Args:
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show user names, repositories contributed to, and follower count"
            - "show profile details and repositories with 3 images"
        start_urls: A list of repository URLs to scrape user data from.
        proxy_config: Proxy configuration for networking (default uses Apify proxy).

    Returns:
        A list containing enriched user data from the specified GitHub repositories.
    """
    print("////////////////////////////////////// GitHub Users scraper initiated")
    print(f"Start URLs: {start_urls}, Proxy Config: {proxy_config}")

    # Prepare the input for the GitHub Users scraper actor
    run_input = {
        "startUrls": start_urls,
        "proxyConfig": proxy_config,
    }

    print("Fetching GitHub user data...")
    # Run the Apify GitHub Users scraper actor
    run = client.actor("dtrungtin/github-users-scraper").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)

    return response


@tool
def fetch_github_search_results(
    content_focus: str,
    url: str = "https://github.com/search?q=python&type=marketplace&query=is%3Asponsorable",
    max_page: int = 0,
    cookies: list = [],
    config: RunnableConfig = None,
) -> list:
    """
    Fetches search results from GitHub using the Apify GitHub Search scraper.

    Args:
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show repository name, description, and stars count"
            - "show repository details, owner, and sponsorship status"
        url: The GitHub search URL to scrape (required).
        max_page: Maximum number of pages to scrape (default is 0). Set to 0 to scrape all pages.
        cookies: Session cookies extracted from the browser (optional).

    Returns:
        A list containing enriched search results from GitHub.
    """
    print("////////////////////////////////////// GitHub Search scraper initiated")
    print(
        f"URL: {url}, Max Pages: {max_page}, Cookies: {'Provided' if cookies else 'Not Provided'}"
    )

    # Prepare the input for the GitHub Search scraper actor
    run_input = {
        "url": url,
        "max_page": max_page,
        "cookies": cookies,
    }

    print("Fetching GitHub search results...")
    # Run the Apify GitHub Search scraper actor
    run = client.actor("saswave/github-search-scraper").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if (
            max_page and len(response) >= max_page
        ):  # Stop fetching if the max page limit is reached
            break

    return response


@tool
def fetch_github_trending(
    content_focus: str,
    trending_type: str = "Repositories",
    date_range: str = "daily",
    language: str = "",
    spoken_language: str = "",
    sponsorable: bool = False,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches trending repositories or developers from GitHub using the Apify GitHub Trending scraper.

    Args:
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show trending repository names, stars count, and languages used"
            - "show developer profiles, top contributions, and sponsor status"
        trending_type: The type of trending search results ("Repositories" or "Developers"; default is "Repositories").
        date_range: Date range for trending ("daily", "weekly", "monthly"; default is "daily").
        language: Programming language filter (default is "").
        spoken_language: Spoken language filter for repositories (default is "").
        sponsorable: Filter developers with sponsorable status (default is False).

    Returns:
        A list containing enriched trending data from GitHub.
    """
    print("////////////////////////////////////// GitHub Trending scraper initiated")
    print(
        f"Trending Type: {trending_type}, Date Range: {date_range}, Language: {language}, Spoken Language: {spoken_language}, Sponsorable: {sponsorable}"
    )

    # Prepare the input for the GitHub Trending scraper actor
    run_input = {
        "trending_type": trending_type,
        "date_range": date_range,
        "language": language,
        "spoken_language": spoken_language,
        "sponsorable": sponsorable,
    }

    print("Fetching GitHub trending data...")
    # Run the Apify GitHub Trending scraper actor
    run = client.actor("saswave/github-trending-repositories-developers").call(
        run_input=run_input
    )

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)

    return response
