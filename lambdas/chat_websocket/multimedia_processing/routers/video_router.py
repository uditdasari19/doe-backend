from .base_router import MediaRouter
import base64
import uuid
import os
import requests
from typing import Optional

import ffmpeg
import boto3
from openai import OpenAI
from tools.apify.youtube_metadata_extractor import extract_youtube_metadata
from tools.apify.youtube_downloader import download_youtube_videos
from tools.apify.vimeo_scraper import fetch_vimeo_videos
import urllib.parse

s3_client = boto3.client("s3")

class VideoRouter(MediaRouter):
    def can_handle(self, url: str, content_type: str) -> bool:
        return (
            "video" in content_type
            or "youtube.com" in url
            or "youtu.be" in url
            or "vimeo.com" in url
        )

    def download_resource(self, url: str) -> Optional[str]:
        unique_id = str(uuid.uuid4())
        video_path = f"/tmp/{unique_id}.mp4"

        try:
            if "youtube.com" in url or "youtu.be" in url:
                # YouTube specific download logic
                return self._download_youtube(url, video_path)
            elif "vimeo.com" in url:
                # Vimeo specific download logic
                return self._download_vimeo(url, video_path)
            elif url.startswith("https://") and "s3" in url:
                # S3 specific download logic
                return self._download_s3_video(url, video_path)
            else:
                # Generic video download
                return self._download_generic_video(url, video_path)
        except Exception as e:
            print(f"Error downloading video: {str(e)}")
            return None

    def _download_youtube(self, url: str, video_path: str) -> Optional[str]:
        try:
            video_download_url = download_youtube_videos([url])[0]["downloadUrl"]
            self._download_video(video_download_url, video_path)
            return video_path
        except Exception as e:
            print(f"Error downloading YouTube video: {str(e)}")
            return None

    def _download_vimeo(self, url: str, video_path: str) -> Optional[str]:
        try:
            video_download_url = fetch_vimeo_videos([url])[0]["downloadUrl"]
            self._download_video(video_download_url, video_path)
            return video_path
        except Exception as e:
            print(f"Error downloading Vimeo video: {str(e)}")
            return None

    def _download_s3_video(self, url: str, video_path: str) -> Optional[str]:
        try:
            bucket_name, object_key = parse_s3_url(url)
            print(f"Downloading video from S3: Bucket - {bucket_name}, Key - {object_key}")

            with open(video_path, "wb") as video_file:
                s3_client.download_fileobj(bucket_name, object_key, video_file)

            print(f"Video downloaded successfully from S3 as {video_path}")
            return video_path
        except Exception as e:
            print(f"Error downloading video from S3: {str(e)}")
            return None

    def _download_generic_video(self, url: str, video_path: str) -> Optional[str]:
        try:
            self._download_video(url, video_path)
            return video_path
        except Exception as e:
            print(f"Error downloading generic video: {str(e)}")
            return None

    def _download_video(self, url: str, filename: str) -> None:
        response = requests.get(url, stream=True)
        if response.status_code == 200:
            with open(filename, "wb") as file:
                for chunk in response.iter_content(chunk_size=1024):
                    if chunk:
                        file.write(chunk)
            print(f"Video downloaded successfully as {filename}")
        else:
            raise Exception(
                f"Failed to download video. Status code: {response.status_code}"
            )

    def fetch_metadata(self, content_path: str, url: str) -> Optional[dict]:
        try:
            metadata = {}

            # Add YouTube-specific metadata if it's a YouTube video
            if "youtube.com" in url or "youtu.be" in url:
                youtube_metadata = extract_youtube_metadata([url])[0]
                metadata.update(youtube_metadata)
            return metadata
        except Exception as e:
            print(f"Error fetching video metadata: {str(e)}")
            return None

    def process_content(self, content_path: str, url: str) -> Optional[str]:
        print("processing video content")
        try:
            unique_id = str(uuid.uuid4())
            base64Frames, audio_path = self._process_video(content_path, unique_id)

            # Get transcription
            client = OpenAI()
            transcription = client.audio.transcriptions.create(
                model="whisper-1",
                file=open(audio_path, "rb"),
            )

            # Generate summary with visual and audio context
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "You are generating a video summary. Create a summary of the provided video and its transcript. Respond in Markdown",
                    },
                    {
                        "role": "user",
                        "content": [
                            "These are the frames from the video.",
                            *map(
                                lambda x: {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": f"data:image/jpg;base64,{x}",
                                        "detail": "low",
                                    },
                                },
                                base64Frames,
                            ),
                            {
                                "type": "text",
                                "text": f"The audio transcription is: {transcription.text}",
                            },
                        ],
                    },
                ],
                temperature=0,
            )

            # Cleanup
            if os.path.exists(audio_path):
                os.remove(audio_path)

            return response.choices[0].message.content

        except Exception as e:
            print(f"Error processing video content: {str(e)}")
            return None

    def _process_video(
        self, video_path: str, unique_id: str, seconds_per_frame: int = 1
    ):
        base64Frames = []
        frames_output_folder = f"/tmp/{unique_id}/output/"
        os.makedirs(frames_output_folder, exist_ok=True)

        # Extract frames
        frames_output_pattern = os.path.join(frames_output_folder, "frame_%04d.jpg")
        ffmpeg.input(video_path).filter("fps", fps=1).output(
            frames_output_pattern, vcodec="mjpeg", qscale=2
        ).run()

        # Process frames (limited to 250)
        frame_files = sorted(os.listdir(frames_output_folder))[:250]
        for frame_file in frame_files:
            frame_path = os.path.join(frames_output_folder, frame_file)
            with open(frame_path, "rb") as image_file:
                base64_data = base64.b64encode(image_file.read()).decode("utf-8")
                base64Frames.append(base64_data)

        # Extract audio
        audio_path = f"/tmp/{unique_id}/output/audio.mp3"
        ffmpeg.input(video_path).output(audio_path).run()

        return base64Frames, audio_path

def parse_s3_url(s3_url):
    s3_url = urllib.parse.unquote_plus(s3_url.replace("https://", ""))
    parts = s3_url.split("/")
    bucket_name = parts[0].split(".")[0]
    object_key = "/".join(parts[1:])
    return bucket_name, object_key