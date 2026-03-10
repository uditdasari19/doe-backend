from typing import List, Optional
from langchain_core.tools import tool
from pydantic import BaseModel, Field
from langchain_core.runnables import RunnableConfig

from tools.spotify.utils.search import search_spotify


class SpotifySearchRequest(BaseModel):
    user_id: str = Field(
        description="The Spotify user ID to authenticate the search.",
        example="user123",
    )
    query: str = Field(
        description="The search query for Spotify.",
        example="Bohemian Rhapsody",
    )
    limit: int = Field(
        description="The maximum number of results to return.",
        example=5,
        default=20,
    )


class SpotifySearchResponse(BaseModel):
    id: Optional[str] = Field(
        description="The unique identifier for the item.",
        example="6rqhFgbbKwnb9MLmUQDhG6",
    )
    name: Optional[str] = Field(
        description="The name of the item.",
        example="Bohemian Rhapsody",
    )
    artists: Optional[str] = Field(
        description="The artist(s) of the track or album.",
        example="Queen",
    )
    album: Optional[str] = Field(
        description="The album name (for tracks).",
        example="A Night at the Opera",
    )
    url: Optional[str] = Field(
        description="The Spotify URL for the item. This cannot be used to play the track directly on the user's device.",
        example="https://open.spotify.com/track/6rqhFgbbKwnb9MLmUQDhG6",
    )
    url_to_stream_spotify_audio_on_user_device: Optional[str] = Field(
        description="The URL to play the track, if available. Use this to play the track directly on the user's device without opening the Spotify app.",
        example="https://p.scdn.co/mp3-preview/dffc674150ec3e1f11d19662bced711d23843e78?cid=35c96878495a414992ffdfb5881d4106",
    )
    genres: Optional[str] = Field(
        description="The genres of the artist (for artist searches).",
        example="Rock, Classic Rock",
    )
    popularity: Optional[int] = Field(
        description="The popularity of the artist (for artist searches).",
        example=80,
    )
    release_date: Optional[str] = Field(
        description="The release date of the album (for album searches).",
        example="1975-11-21",
    )


@tool
def search_spotify_tool(
    request: SpotifySearchRequest,
    config: RunnableConfig = None,
) -> List[SpotifySearchResponse]:
    """
    Search for tracks, artists, or albums on Spotify.
    """
    print("Calling tool search_spotify_tool with request: ", request)
    results = search_spotify(request.user_id, request.query, "track", request.limit)
    print("results: ", results)

    if isinstance(results, str):
        # Handle error case
        raise ValueError(results)

    return [SpotifySearchResponse(**item) for item in results]
