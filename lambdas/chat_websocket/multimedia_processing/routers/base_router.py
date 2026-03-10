from abc import ABC, abstractmethod
from typing import Optional
import os


class MediaRouter(ABC):
    @abstractmethod
    def can_handle(self, url: str, content_type: str) -> bool:
        pass

    @abstractmethod
    def download_resource(self, url: str) -> Optional[str]:
        """Downloads the resource and returns path to downloaded content"""
        pass

    @abstractmethod
    def process_content(self, content_path: str, url: str) -> Optional[str]:
        """Processes the downloaded content"""
        pass

    @abstractmethod
    def fetch_metadata(self, content_path: str, url: str) -> Optional[dict]:
        """Fetches metadata about the content"""
        pass

    def process(self, url: str) -> Optional[str]:
        try:
            content_path = self.download_resource(url)
            if not content_path:
                return None

            processed_content = self.process_content(content_path, url)
            metadata = self.fetch_metadata(content_path, url)

            # Combine processed content and metadata
            result = f"{processed_content}"
            if metadata:
                result += f" [Metadata: {metadata}]"

            return result
        except Exception as e:
            print(f"Error in processing: {str(e)}")
            return None
        finally:
            # Cleanup downloaded content
            if content_path and os.path.exists(content_path):
                os.remove(content_path)
