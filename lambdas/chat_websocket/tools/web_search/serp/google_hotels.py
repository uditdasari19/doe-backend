from typing import Annotated
from datetime import date, timedelta
import os
import requests
from langchain_core.tools import tool
from langchain.schema.runnable import RunnableConfig
import json


@tool
def google_hotels_search(
    location: Annotated[str, "Hotel location to search"],
    check_in: Annotated[str, "Check-in date (YYYY-MM-DD)"] = None,
    check_out: Annotated[str, "Check-out date (YYYY-MM-DD)"] = None,
    guests: Annotated[int, "Number of guests"] = 2,
    config: RunnableConfig = None,
) -> str:
    """
    Performs a Google Hotels search using SerpAPI and returns hotel options.

    Args:
        location (str): Location to search for hotels.
            Example: "Las Vegas Strip"
        check_in (str, optional): Check-in date.
            Example: "2024-07-15"
        check_out (str, optional): Check-out date.
            Example: "2024-07-20"
        guests (int, optional): Number of guests.
            Example: 2
    """
    print("////////////////////////////////////// Google hotels search", location)
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        raise ValueError("SERPAPI_API_KEY environment variable is not set")

    # Calculate dates
    today = date.today()
    default_check_in = today + timedelta(days=30)  # 30 days from today
    default_check_out = today + timedelta(days=35)  # 35 days from today

    # Use provided dates or defaults
    check_in_date = date.fromisoformat(check_in) if check_in else default_check_in
    check_out_date = date.fromisoformat(check_out) if check_out else default_check_out

    # Convert dates to string format
    check_in_str = check_in_date.strftime("%Y-%m-%d")
    check_out_str = check_out_date.strftime("%Y-%m-%d")

    try:
        params = {
            "engine": "google_hotels",
            "q": location,
            "api_key": api_key,
            "gl": "us",
            "hl": "en",
            "check_in_date": check_in_str,
            "check_out_date": check_out_str,
            "adults": guests,
        }

        print("Sending request with params:", params)  # Debug print
        response = requests.get("https://serpapi.com/search", params=params)

        if response.status_code != 200:
            print("Error response:", response.text)
            return f"API Error: {response.text}"

        results = response.json()

        # Debug print to see the raw response
        print("Raw API Response:", json.dumps(results, indent=2))

        formatted_results = []
        properties = results.get("properties", [])
        if properties:
            for hotel in properties:
                # Get location info
                gps = hotel.get("gps_coordinates", {})
                address = None

                # Try to get the street address first
                if isinstance(gps, dict):
                    if "street_address" in gps:
                        address = gps["street_address"]
                    elif "latitude" in gps and "longitude" in gps:
                        # Format as street address if available
                        address = (
                            f"{gps.get('latitude', '')}, {gps.get('longitude', '')}"
                        )

                # Try alternate address fields if no GPS data
                if not address:
                    address = (
                        hotel.get("address", "")
                        or hotel.get("location", {}).get("address", "")
                        or hotel.get("street_address", "")
                        or "Not available"
                    )

                # Clean up the address
                address = address.strip().replace(
                    "\u202f", " "
                )  # Remove unicode spaces

                # Get rating info
                rating_info = {
                    "overall": hotel.get("overall_rating", "Not available"),
                    "reviews_count": hotel.get("reviews", 0),
                    "location_rating": hotel.get("location_rating", "Not available"),
                }

                # Get price info
                rate_per_night = hotel.get("rate_per_night", {})
                total_rate = hotel.get("total_rate", {})
                price_info = {
                    "per_night": rate_per_night.get(
                        "before_taxes_fees",
                        rate_per_night.get("lowest", "Not available"),
                    ),
                    "total": total_rate.get(
                        "before_taxes_fees", total_rate.get("lowest", "Not available")
                    ),
                    "currency": "USD",
                    "check_in": hotel.get("check_in_time", ""),
                    "check_out": hotel.get("check_out_time", ""),
                }

                formatted_result = {
                    "name": hotel.get("name", ""),
                    "address": address,
                    "rating": rating_info,
                    "price": price_info,
                    "amenities": hotel.get("amenities", []),
                    "description": hotel.get("description", "No description available"),
                    "booking_link": hotel.get(
                        "link", hotel.get("serpapi_property_details_link", "")
                    ),
                    "stars": hotel.get("hotel_class", ""),
                    "images": [
                        img.get("original_image") for img in hotel.get("images", [])[:3]
                    ],  # Get first 3 images
                }
                formatted_results.append(formatted_result)

        # Format the output for better readability
        output = []
        for hotel in formatted_results:
            hotel_str = (
                f"\nHOTEL: {hotel['name']}\n"
                f"Class: {hotel['stars']}\n"
                f"Address: {hotel['address']}\n"
                f"Rating: {hotel['rating']['overall']} ({hotel['rating']['reviews_count']} reviews)\n"
                f"Location Rating: {hotel['rating']['location_rating']}\n"
                f"Price per night: {hotel['price']['per_night']}\n"
                f"Total price: {hotel['price']['total']}\n"
                f"Check-in: {hotel['price']['check_in']}\n"
                f"Check-out: {hotel['price']['check_out']}\n"
                f"Description: {hotel['description']}\n"
                f"Amenities: {', '.join(hotel['amenities'])}\n"
                f"Booking Link: {hotel['booking_link']}\n"
                f"{'-' * 80}\n"
            )
            output.append(hotel_str)

        return "\n".join(output)

    except requests.exceptions.RequestException as e:
        return f"Request failed: {str(e)}"


# Example usage
if __name__ == "__main__":
    print("\nExample Google Hotels Search:")
    result = google_hotels_search(
        location="Las Vegas",
        guests=2,
        # Let the function use default dates
    )
    print("result", result)
