from typing import Annotated
import os
import requests
from langchain_core.tools import tool
from langchain.schema.runnable import RunnableConfig


@tool
def ebay_search(
    query: Annotated[str, "The product search query"],
    min_price: Annotated[float, "Minimum price filter"] = None,
    max_price: Annotated[float, "Maximum price filter"] = None,
    condition: Annotated[str, "Item condition"] = None,
    buying_format: Annotated[str, "Buying format"] = None,
    location: Annotated[str, "Item location"] = None,
    free_shipping: Annotated[bool, "Filter for free shipping"] = False,
    top_rated: Annotated[bool, "Filter for top-rated sellers"] = False,
    config: RunnableConfig = None,
) -> str:
    """
    Performs an eBay search using SerpAPI and returns product listings.

    Args:
        query (str): The product search query.
            Example: "vintage pokemon cards"
        min_price (float, optional): Minimum price filter.
            Example: 20.00
        max_price (float, optional): Maximum price filter.
            Example: 100.00
        condition (str, optional): Item condition filter.
            Options: ["new", "used", "not_specified", "for_parts", "manufacturer_refurbished"]
            Example: "used"
        buying_format (str, optional): Buying format filter.
            Options: ["auction", "buy_it_now", "classified_ads"]
            Example: "buy_it_now"
        location (str, optional): Item location filter.
            Options: ["worldwide", "north_america", "europe", "asia"]
            Example: "north_america"
        free_shipping (bool, optional): Filter for items with free shipping.
            Example: True
        top_rated (bool, optional): Filter for top-rated sellers only.
            Example: True
    """
    print("////////////////////////////////////// Ebay search", query)
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        raise ValueError("SERPAPI_API_KEY environment variable is not set")

    params = {
        "api_key": api_key,
        "engine": "ebay",
        "ebay_domain": "ebay.com",
        "_nkw": query,
    }

    if min_price:
        params["_udlo"] = min_price
    if max_price:
        params["_udhi"] = max_price
    if condition:
        params["LH_ItemCondition"] = condition
    if buying_format:
        params["buying_format"] = buying_format
    if location:
        params["_salic"] = location
    if free_shipping:
        params["show_only"] = "FS"
    if top_rated:
        params["show_only"] = "TopRatedSeller"

    response = requests.get("https://serpapi.com/search", params=params)

    # Add error handling and response validation
    try:
        response.raise_for_status()  # Raise an exception for bad status codes
        results = response.json()

        # Debug logging
        print(f"API Response Status: {response.status_code}")
        print(f"Response content: {results}")

        if "error" in results:
            raise ValueError(f"SerpAPI error: {results['error']}")

        formatted_results = []
        if "organic_results" in results:
            for result in results["organic_results"]:
                # Handle price data which might be a string or dict
                price_value = None
                price_currency = None
                if isinstance(result.get("price"), dict):
                    price_value = result["price"].get("extracted")
                    price_currency = result["price"].get("currency", "USD")
                elif isinstance(result.get("price"), str):
                    price_value = result["price"]
                    price_currency = "USD"

                formatted_result = {
                    "title": result.get("title", ""),
                    "price": {
                        "value": price_value,
                        "currency": price_currency,
                        "shipping": result.get("shipping", ""),
                    },
                    "condition": result.get("condition", ""),
                    "buying_format": result.get("buying_format", ""),
                    "location": result.get(
                        "location", {}
                    ),  # Location might be a string or dict
                    "seller": {
                        "name": (
                            result.get("seller", {}).get("username")
                            if isinstance(result.get("seller"), dict)
                            else ""
                        ),
                        "feedback_score": (
                            result.get("seller", {}).get("reviews")
                            if isinstance(result.get("seller"), dict)
                            else None
                        ),
                        "positive_feedback": (
                            result.get("seller", {}).get(
                                "positive_feedback_in_percentage"
                            )
                            if isinstance(result.get("seller"), dict)
                            else None
                        ),
                    },
                    "thumbnail": result.get("thumbnail", ""),
                }

                # Only add bids if it exists
                if "bids" in result:
                    formatted_result["bids"] = {
                        "count": (
                            result["bids"].get("count")
                            if isinstance(result["bids"], dict)
                            else None
                        ),
                        "time_left": (
                            result["bids"].get("time_left")
                            if isinstance(result["bids"], dict)
                            else None
                        ),
                    }

                formatted_results.append(formatted_result)

        if not formatted_results:
            return "No results found matching your criteria."

        return str(formatted_results)

    except requests.RequestException as e:
        return f"Error making request to SerpAPI: {str(e)}"
    except ValueError as e:
        return f"Error processing results: {str(e)}"
    except Exception as e:
        print(f"Debug - Results structure: {results}")  # Add debug print
        return f"Unexpected error: {str(e)}"


# Example usage
if __name__ == "__main__":
    print("\nExample eBay Search:")
    print(
        ebay_search(
            query="watch",
        )
    )
