import requests
import time

from video_utils import get_video


def get_video_record(filename):
    """
    Helper function that fetches the video record from the database.

    Args:
        video_identifier (str): The identifier for the video record (e.g., filename or video ID).

    Returns:
        dict: The video record containing at least the 'upload_completed' field.

    """
    return get_video(filename)


def upload_video_for_processing(
    chat_id, user_id, session_id, video_bytes, max_retries=24, retry_interval=5
):
    """
    Uploads a video for processing and waits until the upload is completed.

    Args:
        video_bytes (bytes): The video file data in bytes.
        max_retries (int): Maximum number of polling attempts. Defaults to 60.
        retry_interval (int): Time to wait between polling attempts in seconds. Defaults to 5.

    Returns:
        dict: The video record once upload is completed.

    Raises:
        Exception: If the upload fails or if upload completion is not confirmed within the retry limit.
    """
    # Step 1: Make POST request to get the signed S3 URL
    post_url = "https://ibt.api.chip.inc/users/upload_video"
    payload = {
        "id": user_id,
        "session_id": session_id,
        "chat_id": chat_id,
    }

    print("Initiating upload of video...")

    try:
        # Making the POST request
        response = requests.post(post_url, json=payload)
        response.raise_for_status()  # Raise an error for bad responses

        # Extracting the signed S3 URL and filename from the response
        response_data = response.json()
        print(f"Received response data {response_data}")
        signed_s3_url = response_data["data"]["signed_s3_url"]
        filename = response_data["data"]["filename"]

        print(f"Successfully received signed URL for video upload: {signed_s3_url}")
        print(f"Filename: {filename}")

    except requests.exceptions.RequestException as e:
        raise Exception(f"Error during POST request: {e}")

    # Step 2: Upload the video bytes using PUT request to the signed S3 URL
    try:
        max_retries_for_put = 3
        for attempt in range(max_retries_for_put):
            try:
                put_response = requests.put(
                    signed_s3_url, data=video_bytes, timeout=30
                )  # Increase timeout
                put_response.raise_for_status()  # Raise an error for bad responses
                print(f"Video upload started successfully: {filename}")
                return {"id": filename}
            except requests.exceptions.SSLError as ssl_error:
                print(
                    f"SSL error during PUT request, attempt {attempt + 1}/{max_retries_for_put}: {ssl_error}"
                )
                time.sleep(1)  # Wait before retrying
            except requests.RequestException as e:
                print(f"Error during PUT request: {e}")
                return
    except Exception as e:
        print(f"Unexpected error: {e}")
