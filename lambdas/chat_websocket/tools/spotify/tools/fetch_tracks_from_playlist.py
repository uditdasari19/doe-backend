from typing import Annotated, List, Optional
from langchain_core.tools import tool
from pydantic import BaseModel, Field
from langchain_core.runnables import RunnableConfig
import requests

from tools.spotify.utils.tracks import fetch_tracks_from_playlist


class FetchTracksFromPlaylistRequest(BaseModel):
    user_id: str = Field(
        description="The Spotify user ID whose playlist tracks are to be fetched.",
        example="user123",
    )
    playlist_url: str = Field(
        description="The Spotify URL of the playlist to fetch tracks from.",
        example="https://open.spotify.com/playlist/5pqPmr2Wd0fHO4bcfKa4S0",
    )


class TrackInfo(BaseModel):
    id: Optional[str] = Field(
        description="The unique identifier for the track.",
        example="1kFNFsAZ4iZy4vjBEtT12I",
    )
    name: Optional[str] = Field(
        description="The name of the track.",
        example="Illuminati - From 'Aavesham'",
    )
    artists: Optional[str] = Field(
        description="A comma-separated string of artist names.",
        example="Sushin Shyam, Dabzee, Vinayak Sasikumar",
    )
    duration_ms: Optional[int] = Field(
        description="The duration of the track in milliseconds.",
        example=212525,
    )
    url: Optional[str] = Field(
        description="The Spotify URL for the track. Use this to open the track in Spotify.",
        example="https://open.spotify.com/track/1kFNFsAZ4iZy4vjBEtT12I",
    )
    url_to_stream_spotify_audio_on_user_device: Optional[str] = Field(
        description="The URL to play the track, if available. Use this to play the track on the user's device without opening the Spotify app.",
        example="https://p.scdn.co/mp3-preview/dffc674150ec3e1f11d19662bced711d23843e78?cid=35c96878495a414992ffdfb5881d4106",
    )


class FetchTracksFromPlaylistResponse(BaseModel):
    tracks: Optional[List[TrackInfo]] = Field(
        description="A list of tracks from the specified playlist.",
    )


@tool
def fetch_tracks_from_spotify_playlist(
    request: FetchTracksFromPlaylistRequest,
    config: RunnableConfig = None,
) -> FetchTracksFromPlaylistResponse:
    """
    Fetch tracks from a given Spotify playlist for a specific user.
    """
    print("calling tool fetch_tracks_from_spotify_playlist with request: ", request)
    user_id = request.user_id
    playlist_url = request.playlist_url
    return fetch_tracks_from_playlist(user_id, playlist_url)
