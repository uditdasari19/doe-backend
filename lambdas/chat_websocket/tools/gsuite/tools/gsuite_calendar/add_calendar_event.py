from typing import Optional
from datetime import datetime
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.gsuite.utils.gsuite_calendar import add_calendar_event


@tool
def add_calendar_event_tool(
    user_id: str,
    summary: str,
    start_time: str,
    end_time: str,
    description: Optional[str] = None,
    location: Optional[str] = None,
    config: RunnableConfig = None,
) -> dict:
    """
    Add a calendar event to the user's Google Calendar. All times are in UTC.

    Args:
        user_id (str): The user ID for whom to add the calendar event. Example: "user@example.com"
        summary (str): The summary or title of the event. Example: "Team Meeting"
        start_time (str): The start time of the event in ISO 8601 format (UTC). Example: "2024-10-20T11:44:41.208934+00:00"
        end_time (str): The end time of the event in ISO 8601 format (UTC). Example: "2024-10-20T11:44:41.208934+00:00"
        description (Optional[str]): The description of the event. Example: "Discuss project progress"
        location (Optional[str]): The location of the event. Example: "Conference Room A"

    Returns:
        dict: A dictionary containing the status of the operation and either the event ID or an error message.
              Example: {"status": "success", "event_id": "abc123xyz"}
    """
    print(f"Adding calendar event with summary: {summary} for user: {user_id}")
    try:
        result = add_calendar_event(
            user_id,
            summary,
            start_time,
            end_time,
            description=description,
            location=location,
        )
        return {"status": "success", "event_id": result.get("id")}
    except Exception as e:
        return {"status": "error", "error": f"Failed to add calendar event: {str(e)}"}
