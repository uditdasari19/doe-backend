from dotenv import load_dotenv
import io
import logging
import requests
import boto3
import uuid
import base64
import json
from time import sleep

# Resource handling imports
from globals.utils import (
    ResourceUsageTracker,
    clear_citations,
    clear_resource_usage_tracker_list,
    get_resource_usage_tracker,
    get_resource_usage_tracker_list,
    set_connection_id,
    set_message_id,
)
from ingest_document_memory import ingest_document_memory

# Message and metadata handling
from message_utils import add_message
from metadata_utils import add_message_to_metadata, get_metadata

# Audio handling
from audio_utils import speech_to_text

# Response generation
from helper import generate_response, generate_response_with_low_latency
from anthropic._exceptions import APIStatusError

# Tag generators
from tag_generator.app_agent import apply_app_tags
from tag_generator.chart_agent import apply_chart_tags
from tag_generator.code_agent import apply_code_tags
from tag_generator.playground_agent import apply_playground_tags
from tag_generator.steps_agent import apply_steps_tags
from tag_generator.text_agent import apply_text_tags


def download_resource_from_s3(file_name, file_type):
    s3 = boto3.client("s3")
    load_dotenv()
    bucket_name = "doe-resources"  # Replace with your actual bucket name

    if file_type == "image":
        file_path = f"images/{file_name}"
    elif file_type == "video":
        file_path = f"videos/{file_name}"
    elif file_type == "document":
        file_path = f"documents/{file_name}"
    elif file_type == "gif":
        file_path = f"gif/{file_name}"
    elif file_type == "audio":
        file_path = f"audio/{file_name}"
    else:
        raise ValueError("Invalid file type. Must be 'image', 'video', or 'document'.")

    try:
        file_obj = io.BytesIO()
        s3.download_fileobj(bucket_name, file_path, file_obj)
        file_obj.seek(0)
        return file_obj.getvalue()
    except Exception as e:
        logging.error(f"Error downloading {file_type} from S3: {str(e)}")
        raise


async def set_global_variables(message_id, connection_id):
    clear_citations()
    await clear_resource_usage_tracker_list()
    set_message_id(message_id)
    set_connection_id(connection_id)


def upload_document_for_processing(
    chat_id, user_id, session_creds, file_blob, file_name, file_ext
):
    ingest_document_memory(user_id, file_blob, file_ext, file_name)


async def lambda_handler(event, context):
    load_dotenv()
    try:
        event_parsed = json.loads(event["body"])

        connection_id = event_parsed["connectionId"]
        body = event_parsed["body"]
    except Exception as e:
        print("Failed")
        print(e)
        event_parsed = event
        connection_id = event_parsed["connectionId"]
        body = event_parsed["body"]

    item = get_metadata(connection_id)
    user_id = item.get("user_id", "No user_id")
    chat = item.get("chat", "No chat")
    existing_messages = item.get("messages", [])

    does_event_require_low_latency = False

    session_creds = item.get("session_creds", "No session id")
    chat_id = chat.get("id")

    message = None
    if "message" in body:
        message = body.get("message")
    elif "encoded_audio" in body:
        audio_bytes = base64.b64decode(body.get("encoded_audio"))
        message = speech_to_text(audio_bytes)
    elif "talk_mode" in body:
        does_event_require_low_latency = True
        audio_bytes = requests.get(body.get("talk_mode"))
        message = speech_to_text(audio_bytes)

    elif "resource_upload" not in body:
        return {
            "statusCode": 400,
            "body": json.dumps("message/encoded_audio is missing in body"),
        }

    if "resource_upload" in body and body["resource_upload"]:
        if "resource_type" not in body or "resource_file_name" not in body:
            return {
                "statusCode": 400,
                "body": json.dumps(
                    "resource_type/resource_file_name is missing in body"
                ),
            }
        resource_type = body["resource_type"]
        resource_file_name = body["resource_file_name"]

        if resource_type not in ("image", "video", "document", "gif", "audio"):
            return {
                "statusCode": 400,
                "body": json.dumps(
                    "resource_type has to be one of image/video/document/gif/audio"
                ),
            }
            # Download the resource from S3

        # Call upload_image_for_processing if the resource is an image

        # if resource_type == "image":
        #     resource_file_name = upload_image_for_processing(
        #         chat_id, user_id, session_creds, resource_content
        #     )
        # # Call upload_video_for_processing if the resource is a video
        # elif resource_type == "video":
        #     resource_file_name = upload_video_for_processing(
        #         chat_id, user_id, session_creds, resource_content
        #     )
        # Call upload_document_for_processing if the resource is a document
        if resource_type == "document":
            resource_content = download_resource_from_s3(
                resource_file_name, resource_type
            )
            file_ext = resource_file_name.split(".")[-1]
            resource_file_name = str(uuid.uuid4())
            upload_document_for_processing(
                chat_id,
                user_id,
                session_creds,
                resource_content,
                resource_file_name,
                file_ext,
            )
        if (
            resource_type == "gif"
            or resource_type == "image"
            or resource_type == "video"
            or resource_type == "audio"
        ):
            upload_resource_text = f"Uploaded {resource_type} (id: {resource_file_name}) successfully at (link : {body['resource_link']}) "
        else:
            upload_resource_text = (
                f"Uploaded {resource_type} (id: {resource_file_name}) successfully.) "
            )
        if not message:
            message = (
                "Can you give a detailed overview of the content in this resource?"
            )
        message = upload_resource_text + message

    if "message_id" in body:
        message_id = body.get("message_id")
        add_message_response = add_message(
            chat_id, message, "User", message_id=message_id
        )
    else:
        add_message_response = add_message(chat_id, message, "User")
        message_id = add_message_response["id"]

    add_message_to_metadata(connection_id, add_message_response)
    is_test_run = event_parsed.get("body", {}).get("isTestRun", False)

    await set_global_variables(message_id, connection_id)

    if does_event_require_low_latency:
        resource_usage_tracker = await ResourceUsageTracker.create(
            usage_name="DoeLite",
            usage_description="Resource usage related to DoeLite",
        )
        audio_url = body.get("talk_mode")
        response_body = await generate_response_with_low_latency(
            connection_id,
            message_id,
            is_test_run,
            user_id,
            message,
            existing_messages,
            chat_id,
            session_creds,
            resource_usage_tracker_id=resource_usage_tracker.id,
            audio_url=audio_url,
        )
    else:
        latitude = None
        longitude = None
        if "latitude" in body and "longitude" in body:
            latitude = body["latitude"]
            longitude = body["longitude"]
        prev_message_summarization_resource_usage_tracker = await ResourceUsageTracker.create(
            usage_name="Previous Message Summarization",
            usage_description="Resource usage related to previous message summarization",
        )

        response_body = await generate_response_with_retry_mechanism(
            connection_id,
            message_id,
            is_test_run,
            user_id,
            message,
            existing_messages,
            chat_id,
            session_creds,
            latitude,
            longitude,
            resource_usage_tracker_id=prev_message_summarization_resource_usage_tracker.id,
        )

    assistant_tagged_response = response_body["response"]

    add_message_response = add_message(
        chat.get("id"), assistant_tagged_response, "Assistant"
    )
    add_message_to_metadata(connection_id, add_message_response)
    response = {
        "statusCode": 200,
        "body": json.dumps(
            {
                "response": assistant_tagged_response,
                "url_to_stream_spotify_audio_on_user_device": response_body.get(
                    "url_to_stream_spotify_audio_on_user_device"
                ),
            }
        ),
    }
    return response


async def generate_response_with_retry_mechanism(
    connection_id,
    message_id,
    is_test_run,
    user_id,
    message,
    existing_messages,
    chat_id,
    session_creds,
    latitude,
    longitude,
    max_retries=5,
    resource_usage_tracker_id: str = None,
):
    retries = 0
    delay = 1
    while retries < max_retries:
        try:
            return await generate_response(
                connection_id,
                message_id,
                is_test_run,
                user_id,
                message,
                existing_messages,
                chat_id,
                session_creds,
                latitude,
                longitude,
                resource_usage_tracker_id=resource_usage_tracker_id,
            )
        except APIStatusError as e:
            retries += 1
            print(
                f"Retry {retries}/{max_retries} due to error: {e} (Status: {e.status_code}, Request ID: {e.request_id})"
            )
            sleep(delay)  # Wait before retrying
            delay *= 2  # Exponential backoff for retry delay
    raise Exception(f"Failed after {max_retries} retries.")


def tag_response(message):
    message = apply_app_tags(message)
    message = apply_chart_tags(message)
    message = apply_code_tags(message)
    message = apply_playground_tags(message)
    message = apply_steps_tags(message)
    message = apply_text_tags(message)
    return message
