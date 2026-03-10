from typing import Dict, Any, Optional
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.gsuite.utils.google_sheets import get_google_sheet_details


@tool
def get_user_google_sheet_details(
    user_id: str, spreadsheet_id: str, config: RunnableConfig = None
) -> Dict[str, Any]:
    """
    Retrieve detailed information about a specific Google Sheet, including its metadata and content.
    This tool provides comprehensive information about the sheet's structure, including all worksheets
    and the actual data contained within the first 1000 rows.

    Args:
        user_id (str): The unique identifier for the user requesting the sheet details.
                      Example: "user123"
        spreadsheet_id (str): The unique identifier of the Google Sheet to retrieve.
                             Example: "1CQHVgyMVHZ2ZWUKJlzzHclG0MB5txz46HdHAi8cWBqM"

    Returns:
        dict: A comprehensive dictionary containing sheet details with the following structure:
            - id (str): The spreadsheet ID. Example: "1CQHVgyMVHZ2ZWUKJlzzHclG0MB5txz46HdHAi8cWBqM"
            - title (str): The sheet's title. Example: "Annual Budget"
            - url (str): Direct access URL. Example: "https://docs.google.com/spreadsheets/d/1CQH..."
            - sheets (list): List of worksheet information, each containing:
                - title (str): Worksheet name. Example: "Sheet1"
                - sheetId (int): Worksheet ID. Example: 0
            - values (list): 2D array of cell values. Example: [["Header1", "Header2"], ["Value1", "Value2"]]

    Example:
        >>> result = get_user_google_sheet_details("user123", "1CQHVgyMVHZ2ZWUKJlzzHclG0MB5txz46HdHAi8cWBqM")
        >>> print(result)
        {
            "id": "1CQHVgyMVHZ2ZWUKJlzzHclG0MB5txz46HdHAi8cWBqM",
            "title": "Annual Budget",
            "url": "https://docs.google.com/spreadsheets/d/1CQHVgyMVHZ2ZWUKJlzzHclG0MB5txz46HdHAi8cWBqM",
            "sheets": [
                {"title": "January", "sheetId": 0},
                {"title": "February", "sheetId": 1}
            ],
            "values": [
                ["Month", "Income", "Expenses"],
                ["January", "5000", "3000"],
                ["February", "5500", "3200"]
            ]
        }
    """
    print(
        f"calling get_user_google_sheet_details tool with user_id: {user_id} and spreadsheet_id: {spreadsheet_id}"
    )
    try:
        return get_google_sheet_details(user_id, spreadsheet_id)
    except Exception as e:
        return {"error": f"Failed to get sheet details: {str(e)}"}
