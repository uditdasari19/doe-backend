from typing import Annotated
import os
import requests
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig


@tool
def google_local_services_search(
    query: Annotated[str, "The service search query"],
    config: RunnableConfig = None,
) -> str:
    """
    Performs a Google Local Services search using SerpAPI and returns service providers.

    Args:
        query (str): The service search query.
            Example: "plumber"
    """
    print("////////////////////////////////////// Google local services search", query)
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        raise ValueError("SERPAPI_API_KEY environment variable is not set")

    # Parameters exactly as shown in documentation
    params = {
        "engine": "google_local_services",
        "q": query,  # Required: defines the service you want to search for
        "data_cid": "6745062158417646970",  # Required: Example CID for Austin, TX
        "hl": "en",  # Optional: language parameter
        "api_key": api_key,
    }

    try:
        response = requests.get("https://serpapi.com/search", params=params)
        response.raise_for_status()
        print(
            f"Request URL (with API key removed): {response.url.split('api_key=')[0]}..."
        )  # Safe debug print
        results = response.json()

        # Format the results according to the documented structure
        if "local_ads" in results:
            formatted_results = []
            for ad in results["local_ads"]:
                formatted_ad = {
                    "title": ad.get("title"),
                    "rating": ad.get("rating"),
                    "reviews": ad.get("reviews"),
                    "phone": ad.get("phone"),
                    "badge": ad.get("badge"),
                    "type": ad.get("type"),
                    "service_area": ad.get("service_area"),
                    "years_in_business": ad.get("years_in_business"),
                    "hours": ad.get("hours", {}),
                    "thumbnail": ad.get("thumbnail"),
                }
                formatted_results.append(formatted_ad)
            return str(formatted_results)
        return str(results)

    except requests.RequestException as e:
        error_msg = str(e)
        if api_key in error_msg:
            error_msg = error_msg.replace(api_key, "***")
        return f"Error making request: {error_msg}"
    except ValueError as e:
        return f"Error parsing JSON: {str(e)}"


# Example usage
if __name__ == "__main__":
    print("\nExample Google Local Services Search:")
    result = google_local_services_search(
        query="electrician",  # Example from the documentation
    )
    print(result)
