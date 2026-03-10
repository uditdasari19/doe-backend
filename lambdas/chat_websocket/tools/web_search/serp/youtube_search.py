from typing import Annotated
import os
import requests
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig


@tool
def youtube_search(
    query: Annotated[str, "The YouTube search query"],
    type: Annotated[str, "Type of content to search"] = "video",
    sort_by: Annotated[str, "Sort order"] = "relevance",
    upload_date: Annotated[str, "Upload date filter"] = None,
    duration: Annotated[str, "Video duration filter"] = None,
    quality: Annotated[str, "Video quality filter"] = None,
    features: Annotated[list, "Special features filter"] = None,
    config: RunnableConfig = None,
) -> str:
    """
    Tool that gets Youtube search results.

    Args:
        query (str): Search query (Required)
        type (str, optional): Content type
            ["video", "channel", "playlist", "live", "all"]
        sort_by (str, optional): Sort order
            ["relevance", "date", "rating", "views", "title"]
        upload_date (str, optional): Upload filter
            ["hour", "today", "week", "month", "year"]
        duration (str, optional): Length filter
            ["short", "medium", "long"]
        quality (str, optional): Quality filter
            ["hd", "4k", "hdr", "360", "vr180"]
        features (list, optional): Feature filters
            ["live", "subtitles", "creative_commons", "360", "vr",
             "3d", "hdr", "location"]
    """
    print("////////////////////////////////////// Youtube search", query)
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        raise ValueError("SERPAPI_API_KEY environment variable is not set")

    params = {
        "engine": "youtube",
        "search_query": query,
        "api_key": api_key,
    }

    if type:
        params["type"] = type
    if sort_by:
        params["sort"] = sort_by
    if upload_date:
        params["date"] = upload_date
    if duration:
        params["duration"] = duration
    if quality:
        params["features"] = quality
    if features:
        current_features = params.get("features", "").split(",")
        current_features.extend(features)
        params["features"] = ",".join(filter(None, current_features))

    print("Request parameters:", params)

    response = requests.get("https://serpapi.com/search", params=params)
    print("Response status:", response.status_code)
    print("Raw response:", response.text)

    try:
        results = response.json()
        formatted_results = {
            "videos": [],
            "playlists": [],
            "channels": [],
            "live_streams": [],
        }

        # Parse video results
        if "video_results" in results:
            for video in results["video_results"]:
                formatted_video = {
                    "title": video.get("title", ""),
                    "url": video.get("link", ""),
                    "thumbnail": video.get("thumbnail", {}).get("static", ""),
                    "duration": video.get("length", ""),
                    "metadata": {
                        "views": video.get("views", ""),
                        "upload_date": video.get("published_date", ""),
                    },
                    "channel": {
                        "name": video.get("channel", {}).get("name", ""),
                        "url": video.get("channel", {}).get("link", ""),
                        "verified": video.get("channel", {}).get("verified", False),
                    },
                    "description": video.get("description", ""),
                }
                formatted_results["videos"].append(formatted_video)

        # Parse channel results
        if "channel_results" in results:
            for channel in results["channel_results"]:
                formatted_channel = {
                    "name": channel.get("title", ""),
                    "url": channel.get("link", ""),
                    "thumbnail": channel.get("thumbnail", ""),
                    "subscribers": channel.get("subscribers", ""),
                    "description": channel.get("description", ""),
                    "verified": channel.get("verified", False),
                }
                formatted_results["channels"].append(formatted_channel)

        # Parse playlist results (if available in the API response)
        if "playlist_results" in results:
            for playlist in results["playlist_results"]:
                formatted_playlist = {
                    "title": playlist.get("title", ""),
                    "url": playlist.get("link", ""),
                    "thumbnail": playlist.get("thumbnail", ""),
                    "video_count": playlist.get("video_count", 0),
                }
                formatted_results["playlists"].append(formatted_playlist)

        return str(formatted_results)

    except Exception as e:
        print("Error parsing response:", str(e))
        return str({"videos": [], "playlists": [], "channels": [], "live_streams": []})


# Example usage
if __name__ == "__main__":
    print("\nExample YouTube Search:")
    result = youtube_search(
        query="python programming tutorial",
        type="video",
        sort_by="relevance",
        upload_date="month",
    )
    print(result)
