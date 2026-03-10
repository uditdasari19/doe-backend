from .base_router import MediaRouter
import uuid
import os
import requests
from typing import Optional
from tools.web_search.utils.image_context_extractor import describe_image
from tools.web_search.utils.gif_context_extractor import summarize_gif_context, fetch_gif_metadata, download_gif
import boto3
from botocore.exceptions import NoCredentialsError
import urllib.parse

s3_client = boto3.client("s3")

class ImageRouter(MediaRouter):
    def can_handle(self, url: str, content_type: str) -> bool:
        """Check if the URL or content type corresponds to an image or GIF."""
        return (
            "image" in content_type
            or any(ext in url.lower() for ext in [".jpg", ".jpeg", ".png", ".gif", ".webp"])
        )

    def download_resource(self, url: str) -> Optional[str]:
        """Download image or GIF based on the URL and return the file path."""
        unique_id = str(uuid.uuid4())
        file_extension = url.split(".")[-1].lower()

        if file_extension == "gif":
            gif_path = f"/tmp/{unique_id}.gif"
            return download_gif(url, gif_path)
        elif url.startswith("https://") and "s3" in url:
            image_path = f"/tmp/{unique_id}.jpg"
            return self._download_from_s3(url, image_path)
        else:
            image_path = f"/tmp/{unique_id}.jpg"
            return self._download_image(url, image_path)

    def _download_image(self, url: str, image_path: str) -> Optional[str]:
        """Download an image file."""
        try:
            response = requests.get(url)
            response.raise_for_status()
            with open(image_path, "wb") as f:
                f.write(response.content)
            return image_path
        except Exception as e:
            print(f"Error downloading image: {str(e)}")
            return None

    def _download_from_s3(self, s3_url: str, local_path: str) -> Optional[str]:
        """Download an image from an S3 bucket."""
        try:
            # Parse bucket name and key from S3 URL
            bucket_name, object_key = parse_s3_url(s3_url)
            with open(local_path, "wb") as gif_file:
                s3_client.download_fileobj(bucket_name, object_key, gif_file)
            
            return local_path
        except NoCredentialsError:
            print("Error: AWS credentials not found.")
            return None
        except Exception as e:
            print(f"Error downloading from S3: {str(e)}")
            return None

    def process_content(self, content_path: str, url: str) -> Optional[str]:
        """Process content based on the type (image or GIF)."""
        if content_path.lower().endswith(".gif"):
            return summarize_gif_context(content_path)  # Directly use content path
        else:
            return describe_image(content_path, url)  # Process image normally

    def fetch_metadata(self, content_path: str, url: str) -> Optional[dict]:
        """Fetch metadata based on file type (image or GIF)."""
        try:
            if content_path.lower().endswith(".gif"):
                return fetch_gif_metadata(content_path)
            else:
                return self._fetch_image_metadata(content_path)
        except Exception as e:
            print(f"Error fetching metadata: {str(e)}")
            return None

    def _fetch_image_metadata(self, content_path: str) -> dict:
        """Fetch metadata for general images."""
        try:
            from PIL import Image
            with Image.open(content_path) as img:
                return {"format": img.format, "size": img.size, "mode": img.mode}
        except Exception as e:
            print(f"Error fetching image metadata: {str(e)}")
            return {}


def parse_s3_url(s3_url):
    s3_url = urllib.parse.unquote_plus(s3_url.replace("https://", ""))
    parts = s3_url.split("/")
    bucket_name = parts[0].split(".")[0]
    object_key = "/".join(parts[1:])
    return bucket_name, object_key