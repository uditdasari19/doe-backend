from typing import Annotated
from langchain_core.tools import tool
from langchain_core.runnables.config import RunnableConfig
from multimedia_processing.routers.video_router import (
    VideoRouter,
)


@tool
def fetch_context_from_video(
    url: Annotated[
        str,
        "The URL of the video to fetch context from.",
    ],
    content_focus: str,
    config: RunnableConfig = None,
) -> str:
    """
    Fetches and returns the context from a video.
    content_focus (str): IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field
    """
    print("////////////////////////////////////// Fetching content from video", url)
    video_router = VideoRouter()
    video_context = video_router.process(url)
    print("Video context: ", video_context)
    return video_context
