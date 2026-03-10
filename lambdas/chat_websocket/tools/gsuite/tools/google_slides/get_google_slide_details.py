from typing import Dict, Any
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.gsuite.utils.google_slides import get_google_slide_details


@tool
def get_user_google_slide_details(
    user_id: str,
    presentation_id: str,
    content_focus: str,
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Retrieve detailed information about a specific Google Slides presentation, including its content,
    structure, and metadata. This tool provides comprehensive information about all slides, layouts,
    and elements within the presentation.

    Args:
        user_id (str): The unique identifier for the user requesting the presentation details.
                      Example: "user123", this should be the same as user for whom chat session is initiated.
        presentation_id (str): The unique identifier of the Google Slides presentation.
                             Example: "1CQHVgyMVHZ2ZWUKJlzzHclG0MB5txz46HdHAi8cWBqM"
        content_focus (str): IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field

    Returns:
        dict: A comprehensive dictionary containing presentation details with the following structure:
            - id (str): The presentation ID
            - title (str): The presentation title
            - url (str): Direct access URL
            - locale (str): Presentation language locale
            - createdTime (str): Creation timestamp
            - modifiedTime (str): Last modification timestamp
            - totalSlides (int): Total number of slides
            - slides (list): List of slide information, each containing:
                - objectId (str): Slide ID
                - slideNumber (int): Slide position
                - title (str): Slide title
                - layout (str): Layout ID
                - elements (list): List of elements on the slide
            - pageSize (dict): Presentation dimensions
            - masters (list): Master slide layouts
            - layouts (list): Available layouts

    Example:
        >>> result = get_user_google_slide_details("user123", "1CQHVgyMVHZ2ZWUKJlzzHclG0MB5txz46HdHAi8cWBqM")
        >>> print(result)
        {
            "id": "1CQHVgyMVHZ2ZWUKJlzzHclG0MB5txz46HdHAi8cWBqM",
            "title": "Q1 Business Review",
            "url": "https://docs.google.com/presentation/d/1CQHVgyMVHZ2ZWUKJlzzHclG0MB5txz46HdHAi8cWBqM",
            "locale": "en",
            "createdTime": "2024-01-01T10:00:00.000Z",
            "modifiedTime": "2024-01-15T14:30:00.000Z",
            "totalSlides": 10,
            "slides": [
                {
                    "objectId": "p1",
                    "slideNumber": 1,
                    "title": "Introduction",
                    "layout": "TITLE",
                    "elements": [
                        {
                            "type": "title",
                            "shape": "TEXT_BOX",
                            "text": "Q1 Business Review"
                        }
                    ]
                }
            ]
        }
    """
    print(
        f"calling get_user_google_slide_details tool with user_id: {user_id} and presentation_id: {presentation_id}"
    )
    try:
        return get_google_slide_details(user_id, presentation_id)
    except Exception as e:
        return {"error": f"Failed to get presentation details: {str(e)}"}
