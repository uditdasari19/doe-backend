import requests
import os
from ..dataclasses.file_info import FileInfo, FileType


def detect_file_info(url: str) -> FileInfo:
    """Detects file type, extension and content type from URL"""
    try:
        # First try HEAD request
        response = requests.head(url, allow_redirects=True, timeout=5)

        # Fall back to GET with stream if HEAD fails
        if response.status_code not in [200, 203]:
            response = requests.get(url, stream=True, timeout=5)
            # Read a small chunk to establish connection but avoid downloading entire file
            next(response.iter_content(chunk_size=1024))

        content_type = response.headers.get("Content-Type", "").lower()
        extension = os.path.splitext(url)[1].lower()

        # Determine file type based on content type and URL patterns
        if "video" in content_type or any(
            domain in url for domain in ["youtube.com", "youtu.be", "vimeo.com"]
        ):
            file_type = FileType.VIDEO
            if not extension:
                extension = ".mp4"
        elif "image" in content_type or extension in [
            ".jpg",
            ".jpeg",
            ".png",
            ".gif",
            ".webp",
        ]:
            file_type = FileType.IMAGE
            if not extension:
                extension = ".jpg"
        elif "audio" in content_type:
            file_type = FileType.AUDIO
            if not extension:
                extension = ".mp3"
        else:
            file_type = FileType.UNKNOWN

        return FileInfo(file_type, extension, content_type)

    except requests.RequestException as e:
        print(f"Error detecting file info: {str(e)}")
        return FileInfo(FileType.UNKNOWN, "", "")
