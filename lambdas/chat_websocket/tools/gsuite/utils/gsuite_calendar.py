import requests
from datetime import datetime, timedelta, timezone
from auth_utils import fetch_third_party_credentials
from tools.gsuite.utils.auth import refresh_access_token

BASE_URL = "https://www.googleapis.com/calendar/v3"


def get_calendar_events(
    user_id, time_min=None, time_max=None, max_results=10, retry=False
):
    credentials = fetch_third_party_credentials(user_id, "gsuite")
    access_token = credentials.get("access_token")
    refresh_token = credentials.get("refresh_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    if not time_min:
        time_min = datetime.now(timezone.utc).isoformat()
    if not time_max:
        time_max = (datetime.now(timezone.utc) + timedelta(days=7)).isoformat()
    print(time_min, time_max)

    params = {
        "timeMin": time_min,
        "timeMax": time_max,
        "maxResults": max_results,
        "singleEvents": True,
        "orderBy": "startTime",
    }

    response = requests.get(
        f"{BASE_URL}/calendars/primary/events", headers=headers, params=params
    )

    if response.status_code == 200:
        events = response.json().get("items", [])
        return [
            {
                "id": event.get("id"),
                "summary": event.get("summary"),
                "start": event.get("start", {}).get("dateTime"),
                "end": event.get("end", {}).get("dateTime"),
                "description": event.get("description"),
                "location": event.get("location"),
                "attendees": [
                    attendee.get("email") for attendee in event.get("attendees", [])
                ],
            }
            for event in events
        ]
    elif response.status_code == 401 and not retry:
        new_access_token = refresh_access_token(user_id, refresh_token)
        if new_access_token:
            return get_calendar_events(
                user_id, time_min, time_max, max_results, retry=True
            )
    else:
        response.raise_for_status()


def add_calendar_event(
    user_id, summary, start_time, end_time, description=None, location=None, retry=False
):
    """
    Add a calendar event for a user.

    Args:
        user_id (str): The user ID for whom to add the calendar event.
        summary (str): The summary or title of the event.
        start_time (str): The start time of the event in ISO 8601 format (UTC). Example: "2024-10-20T11:44:41.208934+00:00"
        end_time (str): The end time of the event in ISO 8601 format (UTC). Example: "2024-10-20T11:44:41.208934+00:00"
        description (Optional[str]): The description of the event.
        location (Optional[str]): The location of the event.
        retry (bool): Whether this is a retry attempt after token refresh.

    Returns:
        dict: A dictionary containing the created event details.

    Raises:
        requests.exceptions.HTTPError: If the request fails and cannot be recovered by token refresh.
    """
    credentials = fetch_third_party_credentials(user_id, "gsuite")
    access_token = credentials.get("access_token")
    refresh_token = credentials.get("refresh_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    event = {
        "summary": summary,
        "start": {"dateTime": start_time, "timeZone": "UTC"},
        "end": {"dateTime": end_time, "timeZone": "UTC"},
    }

    if description:
        event["description"] = description
    if location:
        event["location"] = location

    response = requests.post(
        f"{BASE_URL}/calendars/primary/events", headers=headers, json=event
    )

    if response.status_code == 200:
        return response.json()
    elif response.status_code == 401 and not retry:
        new_access_token = refresh_access_token(user_id, refresh_token)
        if new_access_token:
            return add_calendar_event(
                user_id,
                summary,
                start_time,
                end_time,
                description,
                location,
                retry=True,
            )
    else:
        error_message = f"Error {response.status_code}: {response.text}"
        print(error_message)  # Print error message for debugging
        response.raise_for_status()
