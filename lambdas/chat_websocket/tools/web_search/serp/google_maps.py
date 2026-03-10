from typing import Annotated
import os
import requests
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig


@tool
def google_maps_search(
    query: Annotated[str, "The location or business search query"],
    lat: Annotated[float, "Latitude for location-based search"] = None,
    lng: Annotated[float, "Longitude for location-based search"] = None,
    type: Annotated[str, "Type of place to search for"] = None,
    zoom: Annotated[int, "Zoom level for map (1-20)"] = 14,
    config: RunnableConfig = None,
) -> str:
    """
    Performs a Google Maps search using SerpAPI and returns location results.

    Args:
        query (str): The location or business search query.
            Example: "coffee shops in manhattan"
        lat (float, optional): Latitude for location-based search.
            Example: 40.7128
        lng (float, optional): Longitude for location-based search.
            Example: -74.0060
        type (str, optional): Type of place to search for.
            Options: ["restaurant", "cafe", "bar", "hotel", "store", "museum",
                     "park", "gym", "hospital", "school", "bank", "gas_station"]
            Example: "cafe"
        zoom (int, optional): Zoom level for map view (1-20).
            Example: 15

    """
    print("google maps search called with query: ", query, "lat: ", lat, "lng: ", lng)
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        raise ValueError("SERPAPI_API_KEY environment variable is not set")

    # Base parameters
    params = {
        "engine": "google_maps",
        "api_key": api_key,
        "type": "search",
        "q": query,
    }

    # Add location parameter if coordinates provided
    if lat and lng:
        params["ll"] = f"@{lat},{lng},{zoom}z"

    # Add type filter if specified
    if type:
        params["data"] = type

    response = requests.get("https://serpapi.com/search", params=params)
    results = response.json()

    formatted_results = []
    if "local_results" in results:
        for result in results["local_results"]:
            formatted_result = {
                "name": result.get("title", ""),
                "address": result.get("address", ""),
                "rating": result.get("rating", ""),
                "reviews": result.get("reviews", ""),
                "type": result.get("types", []),
                "hours": result.get("operating_hours", {}),
                "phone": result.get("phone", ""),
                "website": result.get("website", ""),
                "coordinates": {
                    "lat": result.get("gps_coordinates", {}).get("latitude"),
                    "lng": result.get("gps_coordinates", {}).get("longitude"),
                },
            }
            formatted_results.append(formatted_result)

    # Format the results nicely
    formatted_output = []
    for place in formatted_results:
        place_info = [
            f"{place['name']}",
            f"Address: {place['address']}",
            f"Rating: {place['rating']} stars - {place['reviews']} reviews",
            f"Type: {', '.join(place['type'])}",
            f"Hours:",
        ]

        # Add hours if available
        if place["hours"]:
            for day, hours in place["hours"].items():
                place_info.append(f"  {day.capitalize()}: {hours}")

        # Add contact info
        if place["phone"]:
            place_info.append(f"Phone: {place['phone']}")
        if place["website"]:
            place_info.append(f"Website: {place['website']}")

        # Add coordinates if available
        if place["coordinates"]["lat"] and place["coordinates"]["lng"]:
            place_info.append(
                f"Coordinates: {place['coordinates']['lat']}, {place['coordinates']['lng']}"
            )

        formatted_output.append("\n".join(place_info))

    return "\n\n".join(formatted_output)


# Example usage
if __name__ == "__main__":
    print("\nExample Google Maps Search:")
    results = google_maps_search(
        query="coffee shops in manhattan", lat=40.7128, lng=-74.0060
    )
    print(results)
