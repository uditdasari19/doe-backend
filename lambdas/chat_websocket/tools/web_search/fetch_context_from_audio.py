from typing import Annotated
from langchain_core.tools import tool
from langchain_core.runnables.config import RunnableConfig
from multimedia_processing.routers.audio_router import AudioRouter

@tool
def fetch_context_from_audio(
    url: Annotated[
        str,
        "The URL of the audio to fetch context from.",
    ],
    content_focus: str,
    config: RunnableConfig = None
) -> str:
    """
    Fetches and returns the context from a audio.
    content_focus (str): IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field
    """
    print("////////////////////////////////////// Fetching content from audio", url)
    audio_router = AudioRouter()
    audio_context = audio_router.process(url)
    #print("Audio context: ", audio_context)
    return audio_context
