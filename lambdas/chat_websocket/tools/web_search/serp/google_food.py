from typing import Annotated
import os
import requests
from langchain_core.tools import tool
from langchain.schema.runnable import RunnableConfig


@tool
def google_food_search(
    query: Annotated[str, "The food search query"],
    location: Annotated[str, "Location for food search"] = None,
    include_recipes: Annotated[bool, "Include recipe results"] = True,
    config: RunnableConfig = None,
) -> str:
    """
    Google Food search via SerpAPI for food results.

    Args:
        query (str): Food search query.
            Example: "pizza restaurants"
        location (str, optional): Search location.
            Example: "Manhattan, NY" 
        include_recipes (bool, optional): Show recipes.
            Example: True

    """
    print("////////////////////////////////////// Google food search", query)
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        raise ValueError("SERPAPI_API_KEY environment variable is not set")

    # Updated parameters structure
    params = {
        "engine": "google_food",
        "q": query,
        "api_key": api_key,
        "hl": "en",
        "gl": "us",
    }

    # Add optional parameters
    if location:
        params["location"] = location

    # Make the API request with error handling
    try:
        # Add debug print to see what's being sent
        print(f"Making request with params: {params}")

        response = requests.get(
            "https://serpapi.com/search.json", params=params, timeout=30
        )

        # Add debug print to see response
        print(f"Response status code: {response.status_code}")
        print(f"Response content: {response.text[:500]}")

        response.raise_for_status()
        results = response.json()

        # Initialize the formatted results
        formatted_results = {
            "restaurants": [],
            "recipes": [],
            "dietary_info": {},
            "popular_dishes": [],
        }

        # Process local results (restaurants)
        if "local_results" in results:
            for restaurant in results["local_results"]:
                formatted_restaurant = {
                    "name": restaurant.get("title", ""),
                    "type": restaurant.get("type", ""),
                    "rating": {
                        "score": restaurant.get("rating", 0),
                        "reviews_count": restaurant.get("reviews", 0),
                        "price_level": restaurant.get("price", ""),
                    },
                    "location": {
                        "address": restaurant.get("address", ""),
                        "neighborhood": restaurant.get("neighborhood", ""),
                    },
                    "hours": {
                        "is_open_now": restaurant.get("open_state", ""),
                        "schedule": restaurant.get("hours", {}),
                    },
                    "delivery": {
                        "available": "Order online"
                        in restaurant.get("service_options", []),
                        "services": restaurant.get("delivery_services", []),
                    },
                    "menu_highlights": restaurant.get("menu_items", []),
                }
                formatted_results["restaurants"].append(formatted_restaurant)

        # Process knowledge graph if available (for recipe information)
        if include_recipes and "knowledge_graph" in results:
            kg = results["knowledge_graph"]
            if "recipes" in kg:
                formatted_results["recipes"] = kg["recipes"]

        return str(formatted_results)

    except requests.exceptions.RequestException as e:
        return str({"error": f"API request failed: {str(e)}"})
    except KeyError as e:
        return str({"error": f"Unexpected response format: {str(e)}"})
    except Exception as e:
        return str({"error": f"An unexpected error occurred: {str(e)}"})


# Example usage
if __name__ == "__main__":
    print("\nExample Google Food Search:")
    print(
        google_food_search(
            query="pizza restaurants",
            location="Manhattan, NY",
            include_recipes=True,
        )
    )
