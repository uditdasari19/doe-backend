import os
import base64
from PIL import Image, ImageSequence
from openai import OpenAI
import uuid
import requests
import boto3
from dotenv import load_dotenv
import urllib.parse

load_dotenv()

s3_client = boto3.client("s3")

# Initialize OpenAI client
client = OpenAI()
MODEL = "gpt-4o-mini"

def extract_frames_from_gif(gif_path, max_frames=100):
    """Extract frames from a GIF file and return their base64 representations.

    Args:
        gif_path: Path to the GIF file.
        max_frames: Maximum number of frames to extract.

    Returns:
        A list of base64-encoded strings representing each frame.
    """
    base64_frames = []

    try:
        with Image.open(gif_path) as gif:
            # Iterate over frames in the GIF
            for i, frame in enumerate(ImageSequence.Iterator(gif)):
                if i >= max_frames:
                    break

                # Convert frame to RGB format
                frame = frame.convert("RGB")

                # Save the frame to memory as a temporary JPEG
                frame_buffer = f"/tmp/frame_{uuid.uuid4().hex}.jpg"
                frame.save(frame_buffer, format="JPEG")

                # Encode the frame in base64
                with open(frame_buffer, "rb") as f:
                    base64_data = base64.b64encode(f.read()).decode("utf-8")
                    base64_frames.append(base64_data)

                # Remove the temporary frame
                os.remove(frame_buffer)

    except Exception as e:
        print(f"Error extracting frames from GIF: {e}")

    return base64_frames


def summarize_gif_context(gif_path, output_dir="/tmp"):
    """Extracts frames from a GIF and generates a summary of its context.

    Args:
        gif_path: Path to the GIF to be processed.
        output_dir: Directory to save the downloaded GIF (default is "/tmp").

    Returns:
        A textual summary of the GIF.
    """
    print(f"Analyzing GIF: {gif_path}")

    # Step 1: Extract frames from the GIF
    base64_frames = extract_frames_from_gif(gif_path)

    if not base64_frames:
        return "Failed to extract frames from the GIF."

    # Step 2: Generate a summary with visual context using OpenAI GPT
    print(f"Generating summary for GIF: {gif_path}")
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": """You are an assistant generating a summary for a GIF. Use the provided frames to analyze and describe the GIF's visual context. Respond in Markdown.""",
            },
            {
                "role": "user",
                "content": [
                    "Here are the frames from the GIF:",
                    *map(
                        lambda x: {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpg;base64,{x}",
                                "detail": "low",
                            },
                        },
                        base64_frames,
                    ),
                ],
            },
        ],
        temperature=0,
    )

    # Step 3: Return the generated summary
    return response.choices[0].message.content


def is_valid_gif(file_path):
    """Checks if the file at file_path is a valid GIF."""
    try:
        with open(file_path, "rb") as file:
            header = file.read(6)
            return header in [b"GIF89a", b"GIF87a"]
    except Exception as e:
        print(f"Error validating GIF: {e}")
        return False


def download_gif(url, output_dir="/tmp"):
    """Downloads a GIF from the given URL or S3 link and saves it locally."""
    try:
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)

        # Generate a unique filename for the GIF
        gif_filename = os.path.join(output_dir, f"{uuid.uuid4().hex}.gif")

        if url.startswith("https://") and "s3" in url:
            print(f"Downloading GIF from S3: {url}")
            bucket_name, object_key = parse_s3_url(url)
            print("we figured it is S3")
            print(bucket_name, object_key)
            with open(gif_filename, "wb") as gif_file:
                s3_client.download_fileobj(bucket_name, object_key, gif_file)

        else:
            print(f"Downloading GIF from URL: {url}")
            response = requests.get(url, stream=True, allow_redirects=True)

            # Check for a successful response
            if response.status_code == 200:
                with open(gif_filename, "wb") as gif_file:
                    for chunk in response.iter_content(chunk_size=1024):
                        if chunk:
                            gif_file.write(chunk)
            else:
                return f"Failed to download GIF. HTTP Status Code: {response.status_code}"

        # Validate the downloaded file
        if is_valid_gif(gif_filename):
            print(f"GIF downloaded successfully: {gif_filename}")
            return gif_filename
        else:
            os.remove(gif_filename)  # Delete invalid file
            return "The downloaded file is not a valid GIF."

    except Exception as e:
        return f"An error occurred while downloading the GIF: {e}"

def parse_s3_url(s3_url):
    s3_url = urllib.parse.unquote_plus(s3_url.replace("https://", ""))
    parts = s3_url.split("/")
    bucket_name = parts[0].split(".")[0]
    object_key = "/".join(parts[1:])
    return bucket_name, object_key


def fetch_gif_metadata(gif_path):
    """Fetch metadata for the GIF (size, frames, etc.)."""
    try:
        with Image.open(gif_path) as gif:
            return {
                "format": gif.format,
                "size": gif.size,
                "frames": gif.n_frames,
                "duration": gif.info.get("duration", None),
            }
    except Exception as e:
        print(f"Error fetching GIF metadata: {e}")
        return None
