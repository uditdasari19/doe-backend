from typing import Dict, Any
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.gsuite.utils.google_slides import create_google_slide


@tool
def create_user_google_slide(
    user_id: str,
    title: str,
    subtitle: str,
    description: str,
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Create a new Google Slides presentation with a title slide containing the specified content.
    This tool creates a presentation and populates the first slide with a title, subtitle, and
    description text.

    Args:
        user_id (str): The unique identifier for the user who will own the presentation.
                      Example: "user123"
        title (str): The main title for the presentation and first slide.
                    Example: "Q1 2024 Business Strategy"
        subtitle (str): The subtitle text for the first slide.
                       Example: "Growth and Innovation Plans"
        description (str): Additional descriptive text for the first slide.
                          Example: "Strategic overview of our Q1 2024 business initiatives and goals"

    Returns:
        dict: A dictionary containing information about the newly created presentation:
            - presentationId (str): The unique identifier of the new presentation
            - title (str): The title of the presentation as specified
            - url (str): Direct URL to access the presentation

    Example:
        >>> result = create_user_google_slide(
        ...     "user123",
        ...     "Q1 2024 Business Strategy",
        ...     "Growth and Innovation Plans",
        ...     "Strategic overview of our Q1 2024 business initiatives and goals"
        ... )
        >>> print(result)
        {
            "presentationId": "1xyz...abc",
            "title": "Q1 2024 Business Strategy",
            "url": "https://docs.google.com/presentation/d/1xyz...abc"
        }
    """
    print(
        f"calling create_user_google_slide tool with user_id: {user_id}, title: {title}, subtitle: {subtitle}, description: {description}"
    )
    try:
        return create_google_slide(user_id, title, subtitle, description)
    except Exception as e:
        return {"error": f"Failed to create presentation: {str(e)}"}
