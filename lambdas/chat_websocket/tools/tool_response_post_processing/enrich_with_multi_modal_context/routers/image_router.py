from .base_router import MediaRouter
import uuid
import requests
from typing import Optional
import os
from tools.web_search.utils.image_context_extractor import describe_image


class ImageRouter(MediaRouter):
    def can_handle(self, url: str, content_type: str) -> bool:
        return "image" in content_type or any(
            ext in url.lower() for ext in [".jpg", ".jpeg", ".png", ".gif", ".webp"]
        )

    def download_resource(self, url: str) -> Optional[str]:
        unique_id = str(uuid.uuid4())
        image_path = f"/tmp/{unique_id}.jpg"

        try:
            response = requests.get(url)
            with open(image_path, "wb") as f:
                f.write(response.content)
            return image_path
        except Exception as e:
            print(f"Error downloading image: {str(e)}")
            return None

    def process_content(self, content_path: str, url: str) -> Optional[str]:
        print("processing image content")
        return describe_image(url)  # Using existing image description function

    def fetch_metadata(self, content_path: str, url: str) -> Optional[dict]:
        try:
            from PIL import Image

            with Image.open(content_path) as img:
                return {"format": img.format, "size": img.size, "mode": img.mode}
        except Exception as e:
            print(f"Error fetching image metadata: {str(e)}")
            return None
