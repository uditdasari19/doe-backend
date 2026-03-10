import requests
import time

from image_utils import get_image


def get_image_record(filename):
    """
    Helper function that fetches the image record from the database.

    Args:
        filename (str): The identifier for the image record (e.g., filename or image ID).

    Returns:
        dict: The image record containing at least the 'upload_completed' field.
    """
    return get_image(filename)


def upload_image_for_processing(
    chat_id, user_id, session_id, image_bytes, max_retries=24, retry_interval=5
):
    print(
        "upload_image_for_processing called with user_id: ",
        user_id,
        "chat_id: ",
        chat_id,
        "session_id: ",
        session_id,
    )
    """
    Uploads an image for processing and waits until the upload is completed.

    Args:
        image_bytes (bytes): The image file data in bytes.
        max_retries (int): Maximum number of polling attempts. Defaults to 200.
        retry_interval (int): Time to wait between polling attempts in seconds. Defaults to 5.

    Returns:
        dict: The image record once upload is completed.

    Raises:
        Exception: If the upload fails or if upload completion is not confirmed within the retry limit.
    """
    # Step 1: Make POST request to get the signed S3 URL
    post_url = "https://ibt.api.chip.inc/users/upload_image"
    payload = {
        "id": user_id,
        "session_id": session_id,
        "chat_id": chat_id,
    }

    try:
        # Making the POST request
        response = requests.post(post_url, json=payload)
        response.raise_for_status()  # Raise an error for bad responses

        # Extracting the signed S3 URL and filename from the response
        response_data = response.json()
        signed_s3_url = response_data["data"]["signed_s3_url"]
        filename = response_data["data"]["filename"]

        print(f"Successfully received signed URL for image upload: {signed_s3_url}")
        print(f"Filename: {filename}")

    except requests.exceptions.RequestException as e:
        raise Exception(f"Error during POST request: {e}")

    # Step 2: Upload the image bytes using PUT request to the signed S3 URL
    try:
        max_retries_for_put = 3
        for attempt in range(max_retries_for_put):
            try:
                put_response = requests.put(
                    signed_s3_url, data=image_bytes, timeout=30
                )  # Increase timeout
                put_response.raise_for_status()  # Raise an error for bad responses
                print(f"Image upload started successfully: {filename}")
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

    # Step 3: Poll the database to check if the upload is completed
    # retries = 0
    # while retries < max_retries:
    #     try:
    #         # Replace 'filename' with the appropriate identifier if needed
    #         image_record = get_image_record(filename)

    #         # Check if 'upload_completed' field is True
    #         if image_record.get("upload_completed"):
    #             print("Image upload has been completed successfully.")
    #             enumerated_image = f"Captions:\n" + image_record["features"]["caption"]
    #             return {"enumerated_image": enumerated_image, "id": filename}
    #         else:
    #             print(
    #                 f"Upload not completed yet. Retrying in {retry_interval} seconds..."
    #             )
    #     except NotImplementedError as nie:
    #         # Handle the case where the helper function is not yet implemented
    #         print(nie)
    #         raise
    #     except Exception as e:
    #         print(f"Error fetching image record: {e}")
    #         raise

    #     # Wait before the next retry
    #     print("sleeping for 5 seconds")
    #     time.sleep(retry_interval)
    #     retries += 1

    # # If the loop completes without returning, the upload was not confirmed
    # raise Exception("Upload completion not confirmed within the retry limit.")


# Example usage
# with open("/path/to/your/image.jpg", "rb") as file:
#     image_file_bytes = file.read()

# # Upload the image using the bytes of the file
# print(upload_image_for_processing(image_file_bytes))