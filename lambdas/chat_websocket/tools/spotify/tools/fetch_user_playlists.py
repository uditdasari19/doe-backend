from typing import Annotated, List, Optional

from langchain_core.tools import tool
from pydantic import BaseModel, Field
from langchain_core.runnables import RunnableConfig

from tools.spotify.utils.playlist import fetch_user_playlists


class FetchUserPlaylistsRequest(BaseModel):
    user_id: str = Field(
        description="The Spotify user ID whose playlists are to be fetched.",
        example="user123",
    )


class FetchUserPlaylistsResponse(BaseModel):
    id: Optional[str] = Field(
        description="The unique identifier for the playlist.",
        example="5pqPmr2Wd0fHO4bcfKa4S0",
    )
    name: Optional[str] = Field(
        description="The name of the playlist.",
        example="Chill Vibes",
    )
    description: Optional[str] = Field(
        description="The description of the playlist, if provided.",
        example="A collection of chill tracks to relax and unwind.",
        default="",
    )
    tracks: Optional[int] = Field(
        description="The total number of tracks in the playlist.",
        example=42,
    )
    url: Optional[str] = Field(
        description="The Spotify URL for the playlist.",
        example="https://api.spotify.com/v1/playlists/5pqPmr2Wd0fHO4bcfKa4S0",
    )


@tool
def fetch_user_playlists_from_spotify(
    request: FetchUserPlaylistsRequest, config: RunnableConfig = None
) -> FetchUserPlaylistsResponse:
    """
    Fetch playlists for a given user from Spotify.
    """
    print("calling tool fetch_user_playlists_from_spotify with request: ", request)
    user_id = request.user_id
    return fetch_user_playlists(user_id)
