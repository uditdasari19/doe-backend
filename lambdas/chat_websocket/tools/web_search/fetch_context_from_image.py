from typing import Annotated
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from multimedia_processing.routers.image_router import (
    ImageRouter
)


@tool
def fetch_context_from_image(
    url: Annotated[
        str,
        "The URL of the image to fetch context from.",
    ],
    content_focus: str,
    config: RunnableConfig = None,
) -> str:
    """
    Fetches and returns the context description from an image URL.
    content_focus (str): IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field
    """
    print("////////////////////////////////////// Fetching content from image", url)
    image_router = ImageRouter()
    image_context = image_router.process(url)
    print("Image context: ", image_context)
    return image_context
