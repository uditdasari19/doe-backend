from apify_client import ApifyClient
from langchain.tools import tool
import os
from typing_extensions import Annotated
from langchain.schema.runnable import RunnableConfig

API_TOKEN = os.environ["APIFY_API_TOKEN"]
client = ApifyClient(API_TOKEN)


@tool
def fetch_facebook_page(
    content_focus: str,
    page_url: str,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches posts from a Facebook page URL with multimodal support.

    Args:
        content_focus: Specify the fields to return and media to include.
        page_url: URL of the Facebook page to scrape.
    Returns:
        List of enriched posts from the Facebook page.
    """
    run_input = {
        "startUrls": [{"url": page_url}],
        "resultsLimit": 50,
    }
    print("////////////////////////////////////// Facebook page scraper", page_url)
    run = client.actor("apify/facebook-posts-scraper").call(run_input=run_input)

    response = [
        item for item in client.dataset(run["defaultDatasetId"]).iterate_items()
    ]
    return response


@tool
def fetch_facebook_post(
    content_focus: str,
    post_url: str,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches a specific Facebook post with multimodal support.

    Args:
        content_focus: Specify the fields to return and media to include.
        post_url: URL of the Facebook post to scrape.
    Returns:
        List of enriched details from the Facebook post.
    """
    run_input = {
        "startUrls": [{"url": post_url}],
        "resultsLimit": 50,
    }
    print("////////////////////////////////////// Facebook post scraper", post_url)
    run = client.actor("apify/facebook-posts-scraper").call(run_input=run_input)

    response = [
        item for item in client.dataset(run["defaultDatasetId"]).iterate_items()
    ]
    return response


@tool
def fetch_facebook_marketplace(
    content_focus: str,
    marketplace_url: str,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches listings from Facebook Marketplace with multimodal support.

    Args:
        content_focus: Specify the fields to return and media to include.
        marketplace_url: URL of the Facebook Marketplace to scrape.
    Returns:
        List of enriched marketplace listings.
    """
    run_input = {
        "startUrls": [{"url": marketplace_url}],
        "resultsLimit": 50,
    }
    print(
        "////////////////////////////////////// Facebook marketplace scraper",
        marketplace_url,
    )
    run = client.actor("apify/facebook-marketplace-scraper").call(run_input=run_input)

    response = [
        item for item in client.dataset(run["defaultDatasetId"]).iterate_items()
    ]
    return response


@tool
def fetch_facebook_reviews(
    content_focus: str,
    reviews_url: str,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches reviews from a Facebook page with multimodal support.

    Args:
        content_focus: Specify the fields to return and media to include.
        reviews_url: URL of the Facebook reviews to scrape.
    Returns:
        List of enriched reviews from the Facebook page.
    """
    run_input = {
        "startUrls": [{"url": reviews_url}],
        "resultsLimit": 50,
    }
    print(
        "////////////////////////////////////// Facebook reviews scraper", reviews_url
    )
    run = client.actor("apify/facebook-reviews-scraper").call(run_input=run_input)

    response = [
        item for item in client.dataset(run["defaultDatasetId"]).iterate_items()
    ]
    return response


@tool
def fetch_facebook_photos(
    content_focus: str,
    photos_url: str,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches photos from a Facebook page or album with multimodal support.

    Args:
        content_focus: Specify the fields to return and media to include.
        photos_url: URL of the Facebook photos to scrape.
    Returns:
        List of enriched photos from the Facebook page or album.
    """
    run_input = {
        "startUrls": [{"url": photos_url}],
        "resultsLimit": 50,
    }
    print("////////////////////////////////////// Facebook photos scraper", photos_url)
    run = client.actor("apify/facebook-photos-scraper").call(run_input=run_input)

    response = [
        item for item in client.dataset(run["defaultDatasetId"]).iterate_items()
    ]
    return response


@tool
def fetch_facebook_comments(
    content_focus: str,
    comments_url: str,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches comments from a Facebook post with multimodal support.

    Args:
        content_focus: Specify the fields to return and media to include.
        comments_url: URL of the Facebook comments to scrape.
    Returns:
        List of enriched comments from the Facebook post.
    """
    run_input = {
        "startUrls": [{"url": comments_url}],
        "resultsLimit": 50,
    }
    print(
        "////////////////////////////////////// Facebook comments scraper", comments_url
    )
    run = client.actor("apify/facebook-comments-scraper").call(run_input=run_input)

    response = [
        item for item in client.dataset(run["defaultDatasetId"]).iterate_items()
    ]
    return response


@tool
def fetch_facebook_groups(
    content_focus: str,
    groups_url: str,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches posts from Facebook groups with multimodal support.

    Args:
        content_focus: Specify the fields to return and media to include.
        groups_url: URL of the Facebook group to scrape.
    Returns:
        List of enriched group posts.
    """
    run_input = {
        "startUrls": [{"url": groups_url}],
        "resultsLimit": 50,
    }
    print("////////////////////////////////////// Facebook groups scraper", groups_url)
    run = client.actor("apify/facebook-groups-scraper").call(run_input=run_input)

    response = [
        item for item in client.dataset(run["defaultDatasetId"]).iterate_items()
    ]
    return response


@tool
def fetch_facebook_events(
    content_focus: str,
    events_url: str,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches events from a Facebook page with multimodal support.

    Args:
        content_focus: Specify the fields to return and media to include.
        events_url: URL of the Facebook events to scrape.
    Returns:
        List of enriched events.
    """
    run_input = {
        "startUrls": [{"url": events_url}],
        "resultsLimit": 50,
    }
    print("////////////////////////////////////// Facebook events scraper", events_url)
    run = client.actor("apify/facebook-events-scraper").call(run_input=run_input)

    response = [
        item for item in client.dataset(run["defaultDatasetId"]).iterate_items()
    ]
    return response


@tool
def fetch_facebook_hashtag(
    content_focus: str,
    hashtag: str,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches posts containing a specific hashtag with multimodal support.

    Args:
        content_focus: Specify the fields to return and media to include.
        hashtag: Facebook hashtag URL to scrape.
    Returns:
        List of enriched posts containing the hashtag.
    """
    run_input = {
        "startUrls": [{"url": hashtag}],
        "resultsLimit": 50,
        "viewOption": "CHRONOLOGICAL",
    }
    print("////////////////////////////////////// Facebook hashtag scraper", hashtag)
    run = client.actor("apify/facebook-groups-scraper").call(run_input=run_input)

    response = [
        item for item in client.dataset(run["defaultDatasetId"]).iterate_items()
    ]
    return response
