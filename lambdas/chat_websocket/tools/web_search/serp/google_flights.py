from typing import Annotated
from datetime import date, timedelta
import os
import requests
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
import json


@tool
def google_flights_search(
    origin: Annotated[str, "Origin airport code or city"],
    destination: Annotated[str, "Destination airport code or city"],
    departure_date: Annotated[str, "Departure date (YYYY-MM-DD)"],
    return_date: Annotated[str, "Return date (YYYY-MM-DD)"] = None,
    num_adults: Annotated[int, "Number of adult passengers"] = 1,
    cabin_class: Annotated[str, "Preferred cabin class"] = None,
    max_stops: Annotated[int, "Maximum number of stops"] = None,
    airlines: Annotated[list, "Preferred airlines"] = None,
    config: RunnableConfig = None,
) -> str:
    """
    Performs a Google Flights search using SerpAPI and returns flight options.
    Args:
        origin (str): Origin airport code or city.
            Example: "SFO" or "San Francisco"
        destination (str): Destination airport code or city.
            Example: "JFK" or "New York"
        departure_date (str): Date of departure.
            Example: "2024-06-15"
        return_date (str, optional): Date of return for round trips.
            Example: "2024-06-22"
        num_adults (int, optional): Number of adult passengers.
            Example: 2
        cabin_class (str, optional): Preferred cabin class.
            Options: ["economy", "premium_economy", "business", "first"]
            Example: "economy"
        max_stops (int, optional): Maximum number of stops.
            Options: [0, 1, 2]
            Example: 1
        airlines (list, optional): List of preferred airlines.
            Example: ["United", "Delta", "American"]
    """
    print(
        "////////////////////////////////////// Google flights search",
        origin,
        destination,
        departure_date,
    )
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        raise ValueError("SERPAPI_API_KEY environment variable is not set")

    # Validate and adjust dates if needed
    today = date.today()
    if not departure_date:
        # Default to tomorrow if no date provided
        departure_date = (today + timedelta(days=1)).strftime("%Y-%m-%d")
    else:
        # Ensure departure date is not in the past
        departure_date_obj = date.fromisoformat(departure_date)
        if departure_date_obj < today:
            departure_date = (today + timedelta(days=1)).strftime("%Y-%m-%d")

    # Update parameters to match SerpAPI expectations
    params = {
        "engine": "google_flights",
        "departure_id": origin,
        "arrival_id": destination,
        "outbound_date": departure_date,
        "hl": "en",
        "gl": "us",
        "api_key": api_key,
        "type": "2" if not return_date else "1",
    }

    if return_date:
        params["return_date"] = return_date
    if cabin_class:
        # Convert cabin class to SerpAPI format
        class_map = {
            "economy": "1",
            "premium_economy": "2",
            "business": "3",
            "first": "4",
        }
        params["cabin"] = class_map.get(cabin_class.lower(), "1")
    if max_stops is not None:
        params["stops"] = str(max_stops)
    if airlines:
        params["airlines"] = ",".join(airlines)
    if num_adults:
        params["adult"] = str(num_adults)

    # Add debug logging
    # print(f"Making request with params: {params}")

    # Add currency parameter which might be required
    params["currency"] = "USD"

    response = requests.get("https://serpapi.com/search", params=params)
    response.raise_for_status()
    results = response.json()

    # Print the exact structure we're getting
    print("\nAPI Response Keys:", results.keys())
    if "best_flights" in results:
        print(
            "\nBest Flights Structure:",
            json.dumps(results["best_flights"][0], indent=2),
        )

    output = "Available Flights:\n\n"

    # The response shows flights are nested differently
    if "best_flights" in results:
        for idx, flight_option in enumerate(results["best_flights"], 1):
            output += f"Flight Option {idx}:\n"

            # Each flight_option has a 'flights' array containing segments
            if "flights" in flight_option:
                flight = flight_option["flights"][0]  # Get first segment

                # Price is at the flight_option level
                price = flight_option.get("price")
                if price:
                    output += f"  Price: ${price}\n"

                # Flight details are in the flight segment
                if "airline" in flight:
                    output += f"  Carrier: {flight['airline']}"
                    if "flight_number" in flight:
                        output += f" {flight['flight_number']}"
                    output += "\n"

                # Departure info is nested in departure_airport
                if "departure_airport" in flight:
                    dep = flight["departure_airport"]
                    output += (
                        f"  Departure: {dep.get('id', '')} at {dep.get('time', '')}\n"
                    )

                # Arrival info is nested in arrival_airport
                if "arrival_airport" in flight:
                    arr = flight["arrival_airport"]
                    output += (
                        f"  Arrival: {arr.get('id', '')} at {arr.get('time', '')}\n"
                    )

                # Duration is in minutes
                if "duration" in flight:
                    hours = flight["duration"] // 60
                    minutes = flight["duration"] % 60
                    output += f"  Duration: {hours}h {minutes}m\n"

                # Check for layovers/stops
                if len(flight_option["flights"]) > 1:
                    stops = [
                        f["arrival_airport"]["id"]
                        for f in flight_option["flights"][:-1]
                    ]
                    output += f"  Stops: {', '.join(stops)}\n"
                else:
                    output += "  Stops: Direct flight\n"

            output += "\n"
    else:
        output = "No flights found for the specified criteria."

    return output


# Example usage
if __name__ == "__main__":
    # Calculate dates for testing
    future_date = date.today() + timedelta(days=14)
    return_date = future_date + timedelta(days=7)

    # Method 1: Using invoke (preferred way)
    result = google_flights_search.invoke(
        {
            "origin": "SFO",
            "destination": "JFK",
            "departure_date": future_date.strftime("%Y-%m-%d"),
            "return_date": return_date.strftime("%Y-%m-%d"),
            "num_adults": 1,
            "cabin_class": "economy",
        }
    )
    print(result)
