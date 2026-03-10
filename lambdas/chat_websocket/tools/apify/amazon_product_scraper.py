from typing_extensions import Annotated
from apify_client import ApifyClient
from langchain.tools import tool
import os
from langchain_core.runnables import RunnableConfig


API_TOKEN = os.environ["APIFY_API_TOKEN"]
# Initialize Apify client with API token
client = ApifyClient(API_TOKEN)


@tool
def fetch_amazon_product(
    url: str,
    max_items_per_url: int = 500,
    proxy_country: str = "AUTO_SELECT_PROXY_COUNTRY",
    scrape_product_details: bool = True,
    max_offers: int = 0,
    content_focus: str = None,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches product information from an Amazon product URL using Apify.

    Args:
        url: The Amazon product URL to scrape.
        max_items_per_url: Maximum number of items to scrape from the given URL (default is 500).
        proxy_country: Proxy country for scraping, to avoid geo-blocking (default is "AUTO_SELECT_PROXY_COUNTRY").
        scrape_product_details: Whether to extract detailed product information (default is True).
        max_offers: Maximum number of product offers to scrape (default is 0).
        content_focus: IMPORTANT - Explicitly list all information to return. Only the specified fields will be included.
            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show title, price, and description with 3 images"
            - "show title, price, and description with 1 video"
    Returns:
        A list of extracted product data tailored to the `content_focus` specification.
    """
    print("////////////////////////////////////// Amazon Product Scraper")
    print(f"URL: {url}")
    print(f"Content Focus: {content_focus}")

    # Validate the content_focus input
    if content_focus and not content_focus.lower().startswith("show "):
        raise ValueError(
            "Invalid content_focus format. Please start with 'show' and explicitly list all fields."
        )

    # Prepare the input for the Apify Amazon Crawler
    run_input = {
        "categoryOrProductUrls": [{"url": url}],
        "maxItemsPerStartUrl": max_items_per_url,
        "proxyCountry": "US",
        "maxOffers": max_offers,
        "scrapeProductDetails": scrape_product_details,
    }

    print("Fetching Amazon product...")
    run = client.actor("junglee/amazon-crawler").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= 500:  # Break after 500 items
            break
    return response


@tool
def fetch_amazon_reviews(
    product_urls: list,
    max_reviews: int = 100,
    sort: str = "helpful",
    include_gdpr_sensitive: bool = False,
    filter_by_ratings: list = ["allStars"],
    reviews_filter_by_keywords: list = None,
    reviews_cutoff_date: str = None,
    reviews_use_product_variant_filter: bool = False,
    reviews_enqueue_product_variants: bool = False,
    language: str = "en",
    proxy_country: str = "AUTO_SELECT_PROXY_COUNTRY",
    scrape_product_details: bool = False,
    reviews_always_save_category_data: bool = False,
    scrape_quick_product_reviews: bool = True,
    content_focus: str = None,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches reviews for specified Amazon product URLs using the Apify Amazon Reviews scraper.

    Args:
        product_urls: List of Amazon product URLs to scrape reviews for.
        max_reviews: Maximum number of reviews to scrape per product (default is 100).
        sort: Sort reviews by "helpful" or "recent" (default is "helpful").
        include_gdpr_sensitive: Include personal data in scraped reviews (default is False).
        filter_by_ratings: Filter reviews by specific ratings (default is ["allStars"]).
        reviews_filter_by_keywords: Filter reviews containing specific keywords (optional).
        reviews_cutoff_date: Scrape reviews posted after a specific date (optional, format: YYYY-MM-DD); determine using current date.
        reviews_use_product_variant_filter: Scrape reviews only for a selected variant (default is False).
        reviews_enqueue_product_variants: Scrape reviews for all product variants (default is False).
        language: Language of the reviews (default is "en"); determine by user location and query language.
        proxy_country: Proxy country for scraping (default is "AUTO_SELECT_PROXY_COUNTRY").
        scrape_product_details: Include detailed product information (default is False).
        reviews_always_save_category_data: Save category data even if no reviews are found (default is False).
        scrape_quick_product_reviews: Scrape quick reviews using an alternative API (default is True).
        content_focus: IMPORTANT - Explicitly list all information you want to return. Only the specified fields will be included.
            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show reviews, ratings, and comments with 5 images"
            - "show ratings, top comments, and feedback with 3 videos"

    Returns:
        A list of enriched reviews tailored to the `content_focus` specification.
    """
    print("////////////////////////////////////// Amazon Reviews Scraper initiated")
    print(
        f"Product URLs: {product_urls}, Max Reviews: {max_reviews}, Sort: {sort}, Content Focus: {content_focus}"
    )

    # Validate the content_focus input
    if content_focus and not content_focus.lower().startswith("show "):
        raise ValueError(
            "Invalid content_focus format. Please start with 'show' and explicitly list all fields."
        )

    # Prepare the input for the Amazon Reviews Scraper actor
    run_input = {
        "productUrls": [{"url": url} for url in product_urls],
        "maxReviews": max_reviews,
        "sort": sort,
        "includeGdprSensitive": include_gdpr_sensitive,
        "filterByRatings": filter_by_ratings,
        "reviewsFilterByKeywords": reviews_filter_by_keywords,
        "reviewsCutoffDate": reviews_cutoff_date,
        "reviewsUseProductVariantFilter": reviews_use_product_variant_filter,
        "reviewsEnqueueProductVariants": reviews_enqueue_product_variants,
        "language": language,
        "proxyCountry": proxy_country,
        "scrapeProductDetails": scrape_product_details,
        "reviewsAlwaysSaveCategoryData": reviews_always_save_category_data,
        "scrapeQuickProductReviews": scrape_quick_product_reviews,
    }

    print("Fetching Amazon reviews...")
    run = client.actor("junglee/amazon-reviews-scraper").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= max_reviews:  # Stop after max reviews
            break

    return response
