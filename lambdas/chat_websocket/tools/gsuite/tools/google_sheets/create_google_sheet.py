from typing import List, Dict, Any
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.gsuite.utils.google_sheets import create_google_sheet


@tool
def create_user_google_sheet(
    user_id: str,
    title: str,
    data: List[List[str]],
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Create a new Google Sheet with specified title and initial data. This tool allows you to create
    a new spreadsheet in the user's Google Drive and populate it with data in a single operation.
    The sheet will be owned by the user and immediately accessible via the returned URL.

    Args:
        user_id (str): The unique identifier for the user who will own the new sheet.
                      Example: "user123"
        title (str): The name/title for the new spreadsheet. Choose a descriptive name that helps
                    identify the sheet's purpose.
                    Example: "Sales Report 2024"
        data (List[List[str]]): A 2D array representing the rows and columns of data to be inserted.
                               The first row is typically used for headers.
                               Example: [
                                   ["Date", "Product", "Revenue"],
                                   ["2024-01-01", "Widget A", "500"],
                                   ["2024-01-02", "Widget B", "750"]
                               ]

    Returns:
        dict: A dictionary containing information about the newly created sheet:
            - spreadsheetId (str): The unique identifier of the new sheet
            - title (str): The title of the sheet as specified
            - url (str): Direct URL to access the sheet
            - updatedCells (int): Number of cells that were populated with data

    Example:
        >>> data = [
        ...     ["Quarter", "Revenue", "Expenses", "Profit"],
        ...     ["Q1 2024", "100000", "75000", "25000"],
        ...     ["Q2 2024", "120000", "80000", "40000"]
        ... ]
        >>> result = create_user_google_sheet("user123", "2024 Financial Summary", data)
        >>> print(result)
        {
            "spreadsheetId": "1xyz...abc",
            "title": "2024 Financial Summary",
            "url": "https://docs.google.com/spreadsheets/d/1xyz...abc",
            "updatedCells": 12
        }
    """
    print(
        f"calling create_user_google_sheet tool with user_id: {user_id}, title: {title}, data: {data}"
    )
    try:
        return create_google_sheet(user_id, title, data)
    except Exception as e:
        return {"error": f"Failed to create sheet: {str(e)}"}
