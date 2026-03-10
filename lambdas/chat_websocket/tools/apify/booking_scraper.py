import datetime
from apify_client import ApifyClient
from langchain.tools import tool
import os
from typing_extensions import Annotated
from langchain_core.runnables import RunnableConfig

# Get your Apify API token from environment variables
API_TOKEN = os.environ["APIFY_API_TOKEN"]

# Initialize Apify client with the API token
client = ApifyClient(API_TOKEN)


@tool
def fetch_booking_data(
    content_focus: str,
    search: str = None,
    start_urls: list = None,
    max_items: int = 10,
    property_type: str = "none",
    sort_by: str = "distance_from_search",
    min_score: str = None,
    stars_count_filter: str = "any",
    currency: str = "USD",
    language: str = "en-gb",
    check_in: str = None,
    check_out: str = None,
    flex_window: str = None,
    rooms: int = 1,
    adults: int = 2,
    children: int = 0,
    min_max_price: str = None,
    proxy_config: dict = {"useApifyProxy": True},
    config: RunnableConfig = None,
) -> list:
    """
    Fetches hotel data from Booking.com using the Apify Booking scraper.

    Args:
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show hotel name, location, price, and amenities with 5 images"
            - "show hotel reviews, star rating, and distance to city center"
        search: Destination name for the search (optional, disabled if start_urls is used).
        start_urls: URLs to start the crawl (optional).
        max_items: Maximum number of results to fetch (default is 10).
        property_type: Type of property to filter by (default is "none"). Must match predefined property types. Must be one of the following: "none", "Hotels", "Apartments", "Hostels", "Guest houses", "Homestays", "Bed and breakfasts", "Holiday homes", "Boats", "Villas", "Motels", "Resorts", "Holiday parks", "Campsites", "Luxury tents"
        sort_by: Attribute to sort results by (default is "distance_from_search"). Must match predefined sort types.
        stars_count_filter: Filter by star ratings (default is "any").
        currency: Currency for displayed prices (default is "USD").
        language: Language for the website (default is "en-gb").
        check_in: Check-in date in "yyyy-mm-dd" format (optional).
        check_out: Check-out date in "yyyy-mm-dd" format (optional).
        flex_window: Number of days to flex around the selected dates (optional).
        rooms: Number of rooms to search for (default is 1).
        adults: Number of adults (default is 2).
        children: Number of children (default is 0).
        min_max_price: Minimum and maximum price range per night (optional, e.g., "100-200").
        proxy_config: Proxy configuration for the scraper (default uses Apify proxy).
    Returns:
        A list containing enriched hotel data from Booking.com.
    """
    print("////////////////////////////////////// Booking.com Scraper initiated")
    print(
        f"Search: {search}, Max Items: {max_items}, Sort By: {sort_by}, Stars Filter: {stars_count_filter}"
    )

    # Prepare the input for the Booking.com scraper actor
    run_input = {
        "search": search,
        "startUrls": start_urls,
        "maxItems": max_items,
        "propertyType": property_type,
        "sortBy": sort_by,
        "starsCountFilter": stars_count_filter,
        "currency": currency,
        "language": language,
        "checkIn": check_in,
        "checkOut": check_out,
        "flexWindow": flex_window,
        "rooms": rooms,
        "adults": adults,
        "children": children,
        "minMaxPrice": min_max_price,
        "proxyConfig": proxy_config,
    }

    # Remove unused keys
    run_input = {k: v for k, v in run_input.items() if v is not None}

    print("Fetching data from Booking.com...")
    # Run the Apify Booking scraper actor
    run = client.actor("voyager/booking-scraper").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= max_items:  # Stop fetching after reaching the max items
            break

    # Enrich the response with multimodal context
    return response


@tool
def fetch_booking_reviews(
    content_focus: str,
    start_urls: list,
    max_reviews_per_hotel: int = 10,
    sort_reviews_by: str = "f_relevance",
    cutoff_date: str = None,
    review_scores: list = ["ALL"],
    proxy_config: dict = {"useApifyProxy": True},
    config: RunnableConfig = None,
) -> list:
    """
    Fetches hotel reviews from Booking.com using the Apify Booking Reviews scraper.

    Args:
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show reviewer name, review text, and score with 3 images"
            - "show review summaries, scores, and keywords with 2 charts"
        start_urls: List of Booking.com hotel URLs to scrape reviews from (required).
        max_reviews_per_hotel: Maximum number of reviews to scrape per hotel (default is 10).
        sort_reviews_by: Review attribute to sort reviews by (default is "f_relevance").
        cutoff_date: Date to filter reviews (only reviews newer/older than this date).
        review_scores: List of review scores to filter by (default is ["ALL"]).
        proxy_config: Proxy configuration for the scraper (default uses Apify proxy).

    Returns:
        A list containing enriched reviews data from Booking.com.
    """
    print(
        "////////////////////////////////////// Booking.com Reviews Scraper initiated"
    )
    print(
        f"Start URLs: {start_urls}, Max Reviews: {max_reviews_per_hotel}, Sort Reviews By: {sort_reviews_by}"
    )

    # Prepare the input for the Booking.com Reviews scraper actor
    run_input = {
        "startUrls": start_urls,
        "maxReviewsPerHotel": max_reviews_per_hotel,
        "sortReviewsBy": sort_reviews_by,
        "cutoffDate": cutoff_date,
        "reviewScores": review_scores,
        "proxyConfig": proxy_config,
    }

    # Remove unused keys
    run_input = {k: v for k, v in run_input.items() if v is not None}

    print("Fetching reviews data from Booking.com...")
    # Run the Apify Booking Reviews scraper actor
    run = client.actor("voyager/booking-reviews-scraper").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= max_reviews_per_hotel * len(start_urls):  # Limit results
            break

    # Enrich the response with multimodal context
    return response


if __name__ == "__main__":
    # Example usage
    results = fetch_booking_reviews(
        start_urls=[
            {"url": "https://www.booking.com/hotel/cz/jeromehouse.en-gb.html"},
            {
                "url": "https://www.booking.com/hotel/us/marriott-marquis-new-york.en-gb.html"
            },
        ],
        max_reviews_per_hotel=100,
        sort_reviews_by="f_recent_desc",
        review_scores=["9", "10"],
        cutoff_date="2023-01-01",
    )
    print(results)
