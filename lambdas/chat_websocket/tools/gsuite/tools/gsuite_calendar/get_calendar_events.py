from typing import Optional, List
from datetime import datetime, timezone
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.gsuite.utils.gsuite_calendar import get_calendar_events


@tool
def get_calendar_events_tool(
    user_id: str,
    time_min: Optional[str] = None,
    time_max: Optional[str] = None,
    max_results: Optional[int] = 10,
    config: RunnableConfig = None,
) -> dict:
    """
    Fetch calendar events for the user based on the given time range (UTC).

    Args:
        user_id (str): The user ID for whom to fetch calendar events. Example: "user@example.com"
        time_min (Optional[str]): The start time for the event search in ISO 8601 format (UTC). Example: "2024-10-20T11:44:41.208934+00:00"
        time_max (Optional[str]): The end time for the event search in ISO 8601 format (UTC). Example: "2024-10-27T11:44:41.208952+00:00"
        max_results (Optional[int]): The maximum number of events to return. Default is 10. Example: 5

    Returns:
        dict: A dictionary containing the status of the operation and either the events or an error message.
              Example: {
                  "status": "success",
                  "events": [
                      {
                          "id": "1234567890abcdef",
                          "summary": "Team Meeting",
                          "start": "2024-10-22T10:00:00+00:00",
                          "end": "2024-10-22T11:00:00+00:00",
                          "description": "Weekly team sync-up",
                          "location": "Conference Room A",
                          "attendees": ["user1@example.com", "user2@example.com"]
                      }
                  ]
              }
    """
    print(
        f"Fetching calendar events for user: {user_id} with time_min: {time_min}, time_max: {time_max}, and max_results: {max_results}"
    )
    try:
        events = get_calendar_events(
            user_id, time_min=time_min, time_max=time_max, max_results=max_results
        )
        return {"status": "success", "events": events}
    except Exception as e:
        print(f"Error fetching calendar events: {str(e)}")
        return {
            "status": "error",
            "error": f"Failed to fetch calendar events: {str(e)}",
        }
