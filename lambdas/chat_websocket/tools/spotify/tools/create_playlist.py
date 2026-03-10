from typing import Optional
from langchain_core.tools import tool
from pydantic import BaseModel, Field
from langchain_core.runnables import RunnableConfig

from tools.spotify.utils.playlist import create_playlist


class CreatePlaylistRequest(BaseModel):
    user_id: str = Field(
        description="The Spotify user ID for whom the playlist will be created.",
        example="user123",
    )
    playlist_name: str = Field(
        description="The name of the new playlist to be created.",
        example="My Awesome Playlist",
    )
    description: Optional[str] = Field(
        description="An optional description for the playlist.",
        example="A collection of my favorite songs",
        default="",
    )
    public: Optional[bool] = Field(
        description="Whether the playlist should be public or private.",
        example=True,
        default=True,
    )
    parent_agent_id: str = (None,)


class CreatePlaylistResponse(BaseModel):
    id: Optional[str] = Field(
        description="The unique identifier for the created playlist.",
        example="5pqPmr2Wd0fHO4bcfKa4S0",
    )
    name: Optional[str] = Field(
        description="The name of the created playlist.",
        example="My Awesome Playlist",
    )
    description: Optional[str] = Field(
        description="The description of the created playlist.",
        example="A collection of my favorite songs",
    )
    tracks: Optional[int] = Field(
        description="The total number of tracks in the playlist (initially 0).",
        example=0,
    )
    url: Optional[str] = Field(
        description="The Spotify URL for the created playlist.",
        example="https://open.spotify.com/playlist/5pqPmr2Wd0fHO4bcfKa4S0",
    )


@tool
def create_spotify_playlist(
    request: CreatePlaylistRequest, config: RunnableConfig = None
) -> CreatePlaylistResponse:
    """
    Create a new playlist for a given user on Spotify.
    """
    print("Calling tool create_spotify_playlist with request: ", request)
    user_id = request.user_id
    playlist_name = request.playlist_name
    description = request.description
    public = request.public

    result = create_playlist(user_id, playlist_name, description, public)

    if isinstance(result, dict):
        return CreatePlaylistResponse(**result)
    else:
        raise ValueError(result)
