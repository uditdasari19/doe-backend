from pydantic import BaseModel, Field
from typing import List, Optional


class Response(BaseModel):
    """Final response to user."""

    response: str = Field(
        description="The final answer to the user's query, without any thought process explanation."
    )
    url_to_stream_spotify_audio_on_user_device: Optional[List[str]] = Field(
        default=None,
        description="The URL that can be used to stream Spotify audio on the user's device. This is only set if the user asks to play something. This url should always start with https://p.scdn.co/",
    )
