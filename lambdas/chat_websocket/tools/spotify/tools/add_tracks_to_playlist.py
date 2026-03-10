from typing import List, Optional, Union

from langchain_core.tools import tool
from pydantic import BaseModel, Field
from langchain_core.runnables import RunnableConfig

from tools.spotify.utils.tracks import add_tracks_to_playlist


class AddTracksToPlaylistRequest(BaseModel):
    user_id: str = Field(
        description="The Spotify user ID for whom the tracks will be added to the playlist.",
        example="user123",
    )
    playlist_id: str = Field(
        description="The ID of the Spotify playlist to add tracks to.",
        example="5pqPmr2Wd0fHO4bcfKa4S0",
    )
    track_uris: Union[str, List[str]] = Field(
        description="The Spotify track URI(s) to add. Can be a single track URI string or a list of track URI strings.",
        example=["spotify:track:1234567890", "spotify:track:0987654321"],
    )


class AddTracksToPlaylistResponse(BaseModel):
    message: Optional[str] = Field(
        description="A success message indicating the number of tracks added.",
        example="2 tracks added successfully",
    )
    error: Optional[str] = Field(
        description="An error message if the operation failed.",
        example="Failed to add tracks. Please reauthorize your Spotify account.",
    )


@tool
def add_tracks_to_spotify_playlist(
    request: AddTracksToPlaylistRequest, config: RunnableConfig = None
) -> AddTracksToPlaylistResponse:
    """
    Add one or more tracks to a specified Spotify playlist.
    """
    print("Calling tool add_tracks_to_spotify_playlist with request: ", request)
    result = add_tracks_to_playlist(
        request.user_id, request.playlist_id, request.track_uris
    )
    return AddTracksToPlaylistResponse(**result)
