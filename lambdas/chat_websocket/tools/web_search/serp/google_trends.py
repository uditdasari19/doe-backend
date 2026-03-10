from typing import Annotated
import os
import requests
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig


@tool
def google_trends_search(
    query: Annotated[str, "The trend search query"],
    time_range: Annotated[str, "Time range for trend data"] = "today 12-m",
    geo: Annotated[str, "Geographic location"] = None,
    category: Annotated[int, "Search category ID"] = 0,
    property_type: Annotated[str, "Type of search property"] = None,
    compare_queries: Annotated[list, "List of queries to compare"] = None,
    config: RunnableConfig = None,
) -> str:
    """
    Performs a Google Trends search using SerpAPI and returns trend data.

    Args:
        query (str): The trend search query.
            Example: "artificial intelligence"
        time_range (str, optional): Time range for trend data.
            Options: ["now 1-H", "now 4-H", "now 1-d", "today 1-m", "today 3-m", "today 12-m", "today 5-y"]
            Example: "today 12-m"
        geo (str, optional): Geographic location code.
            Options: ["US", "GB", "FR", "DE", etc.]
            Example: "US"
        category (int, optional): Google Trends category ID.
            Options: [0 (All), 3 (Arts & Entertainment), 7 (Finance), etc.]
            Example: 0
        property_type (str, optional): Type of search property.
            Options: ["", "youtube", "news", "images", "froogle"]
            Example: "youtube"
        compare_queries (list, optional): List of queries to compare against main query.
            Example: ["Python", "JavaScript"]
    """
    print("////////////////////////////////////// Google trends search", query)
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        return "Error: SERPAPI_API_KEY environment variable not set"

    # Base parameters
    params = {
        "engine": "google_trends",
        "api_key": api_key,
        "date": time_range,
        "tz": "420",  # Default timezone (PDT)
    }

    # Handle single query vs multiple queries
    if compare_queries:
        params["q"] = f"{query},{','.join(compare_queries)}"
        params["data_type"] = "GEO_MAP"  # For comparison data
    else:
        params["q"] = query
        params["data_type"] = "TIMESERIES"  # Default to time series data

    # Add optional parameters
    if geo:
        params["geo"] = geo
    if category:
        params["cat"] = category
    if property_type:
        params["gprop"] = property_type

    try:
        response = requests.get("https://serpapi.com/search", params=params)
        response.raise_for_status()
        results = response.json()

        # Format the response based on data type
        formatted_results = {
            "interest_over_time": results.get("interest_over_time", {}).get(
                "timeline_data", []
            ),
            "related_topics": results.get("related_topics", {}),
            "related_queries": results.get("related_queries", {}),
            "geographic_data": results.get("interest_by_region", []),
            "comparison_data": results.get("compared_breakdown_by_region", []),
        }

        return str(formatted_results)

    except requests.RequestException as e:
        return f"Error making request: {str(e)}"
    except Exception as e:
        return f"Error processing results: {str(e)}"


if __name__ == "__main__":
    print("\nExample Google Trends Search:")
    # Example 1: Single query trend
    result = google_trends_search(
        query="artificial intelligence", time_range="today 12-m", category=0
    )
    print(result)

    # Example 2: Compare multiple queries
    result = google_trends_search(
        query="Python", compare_queries=["JavaScript", "Java"], time_range="today 12-m"
    )
    print("\nComparison Result:")
    print(result)
