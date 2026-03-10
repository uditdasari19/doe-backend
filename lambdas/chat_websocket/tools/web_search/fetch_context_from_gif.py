from typing import Annotated
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig 
import requests
from multimedia_processing.routers.image_router import (
    ImageRouter
)


@tool
def fetch_context_from_gif(
    url: Annotated[
        str,
        "The URL of the GIF to fetch context from.",
    ],
    content_focus: str,
    config: RunnableConfig = None,
) -> str:
    """
    Fetches and returns the context from a GIF.
    content_focus (str): IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field
    """
    print("////////////////////////////////////// Fetching content from gif", url)
    image_router = ImageRouter()
    gif_context = image_router.process(url)
    print("GIF context: ", gif_context)
    return gif_context
