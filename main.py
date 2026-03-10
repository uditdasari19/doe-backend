import argparse
import sys
import uuid
import os
import json
import subprocess
import boto3
import asyncio

from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv("lambdas/chat_websocket/.env", override=True)
from lambdas.create_new_chat.app import lambda_handler as create_new_chat_handler
from lambdas.chat_websocket.app import (
    lambda_handler as chat_websocket_handler,
)
from lambdas.authenticate_chat_websocket.app import (
    lambda_handler as authenticate_chat_websocket_handler,
)
from lambdas.chat_websocket.tools.spotify.utils.auth import (
    grant_user_authorization_to_doe as grant_spotify_authorization,
)
from lambdas.chat_websocket.tools.notion.utils.auth import (
    grant_user_authorization_to_doe as grant_notion_authorization,
)
from lambdas.chat_websocket.tools.miro.utils.auth import (
    grant_user_authorization_to_doe as grant_miro_authorization,
)
from lambdas.chat_websocket.tools.github.utils.auth import (
    grant_user_authorization_to_doe as grant_github_authorization,
)
from lambdas.chat_websocket.tools.gsuite.utils.auth import (
    grant_user_authorization_to_doe as grant_gsuite_authorization,
)
from lambdas.chat_websocket.tools.gitlab.utils.auth import (
    grant_user_authorization_to_doe as grant_gitlab_authorization,
)
from lambdas.chat_websocket.tools.slack.utils.auth import (
    grant_user_authorization_to_doe as grant_slack_authorization,
)

# List to store the conversation history
conversation_history = []
previous_conversation = None
USER_ID = "jordan"

# User settings
user_settings = {"comprehensive_web_search": False}

# Initialize S3 client
s3_client = boto3.client("s3")


def upload_file_to_s3(file_blob, folder_name, file_name):
    """
    Upload a file blob to S3 bucket.

    :param file_blob: The file content as bytes
    :param folder_name: The folder name in S3 bucket (e.g., 'images', 'videos', 'documents', 'gif)
    :param file_name: The name of the file to be saved in S3
    :return: The S3 object key of the uploaded file
    """
    bucket_name = "doe-resources"  # Replace with your actual bucket name
    object_key = f"{folder_name}/{file_name}"

    try:
        response = s3_client.put_object(
            Bucket=bucket_name, Key=object_key, Body=file_blob
        )
        print(response)
        print(f"File uploaded successfully to {bucket_name}/{object_key}")
        region = s3_client.meta.region_name
        s3_url = f"https://{bucket_name}.s3.{region}.amazonaws.com/{object_key}"
        print(object_key)
        return s3_url
    except Exception as e:
        print(f"Error uploading file to S3: {str(e)}")
        raise


def format_message(sender, message, chat_id=None):
    """Format the message into a chat bubble style."""
    if sender == "user":
        return f"\n\n  [You]:\n    {message}\n"
    elif sender == "doe":
        return f"\n\n  [Doe - Chat ID: {chat_id}]:\n    {message}\n"
    return message


def play_spotify_audio(audio_urls):
    """Helper function to play Spotify audio URLs using mpv."""
    # print("audio_urls in play_spotify_audio: ", audio_urls)
    if audio_urls:
        for url in audio_urls:
            print(f"Playing audio from: {url}")
            try:
                subprocess.run(["mpv", url], check=True)
            except subprocess.CalledProcessError as e:
                print(f"Error playing audio: {e}")
            except FileNotFoundError:
                print("Error: mpv player not found. Please install mpv to play audio.")


# play_spotify_audio(
#     {
#         "response": "Great! I've found the song 'Illuminati' from Aavesham for you. I'm playing it now. Enjoy the music!",
#         "url_to_stream_spotify_audio_on_user_device": [
#             "https://p.scdn.co/mp3-preview/dffc674150ec3e1f11d19662bced711d23843e78?cid=35c96878495a414992ffdfb5881d4106"
#         ],
#     }
# )


def sync_chat_websocket_handler(event, context):
    """Synchronous wrapper for the async chat_websocket_handler"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    response = loop.run_until_complete(chat_websocket_handler(event, context))
    loop.close()
    return response


def chat_with_doe(connection_id, chat_id, user_id, session_id):
    """Chat with Doe by calling the chat_websocket Lambda function directly."""
    global conversation_history, previous_conversation

    while True:
        prompt = "Ask Doe a question (or type 'exit' to quit, '!menu' to return to the main menu, '!upload' to upload a resource, '!auth' for authorization options, '!talk' for talk mode, or '!settings' to change settings): "
        sys.stdout.write(prompt)
        sys.stdout.flush()

        message = input()
        if message.strip() == "":
            print("Please enter a mesage")
            continue

        if message.lower() == "exit":
            print("Exiting chat.")
            break

        if message.lower() == "!menu":
            print("Returning to the main menu.")
            return  # Return to the main menu

        if message.lower() == "!upload":
            handle_upload(connection_id, chat_id, user_id, session_id)
            continue

        if message.lower() == "!auth":
            handle_auth(user_id)
            continue

        if message.lower() == "!settings":
            handle_settings()
            continue

        print(format_message("user", message))

        sys.stdout.write("Doe is thinking...")
        sys.stdout.flush()

        event = {
            "connectionId": connection_id,
            "body": {
                "message": message,
                "message_id": str(uuid.uuid4()),
                "isTestRun": True,
                "performComprehensiveWebSearch": user_settings[
                    "comprehensive_web_search"
                ],
            },
        }

        if message.lower() == "!talk":
            audio_url = get_audio_url()

            event["body"].pop("message")
            event["body"]["talk_mode"] = audio_url

        # event = json.dumps(event)

        try:
            # Use the sync wrapper instead of the async handler directly
            response = sync_chat_websocket_handler(event, None)
            print("response: ", response)
            response_body = json.loads(response["body"])

            sys.stdout.write("\033[F" * 1)
            sys.stdout.flush()

            if response_body:
                conversation_history.append({"role": "User", "content": message})
                conversation_history.append(
                    {"role": "Assistant", "content": response_body["response"]}
                )
                print("\n\n\n")
                print(format_message("doe", response_body["response"], chat_id))
                previous_conversation = (
                    connection_id,
                    chat_id,
                    message,
                    response_body["response"],
                )

                play_spotify_audio(
                    response_body["url_to_stream_spotify_audio_on_user_device"]
                )
            else:
                print("Failed to get a valid response from Doe.")
        except Exception as e:
            print(f"Error calling chat_websocket Lambda function: {e}")


def handle_upload(connection_id, chat_id, user_id, session_id):
    """Handle the upload of documents, images, or videos."""
    while True:
        print("\nUpload Options:")
        print("1. Upload Document")
        print("2. Upload Image")
        print("3. Upload Video")
        print("4. Upload GIF")
        print("5. Upload Audio")
        print("6. Back to Chat")

        option = input("Choose an option (1/2/3/4/5/6): ").strip()

        if option == "6":
            print("Returning to the chat.")
            return

        if option == "1":
            event = upload_document(chat_id, connection_id, user_id, session_id)
            if event:
                process_uploaded_resource(event, chat_id, user_id, session_id)
        elif option == "2":
            event = upload_image(chat_id, connection_id, user_id, session_id)
            if event:
                process_uploaded_resource(event, chat_id, user_id, session_id)
        elif option == "3":
            event = upload_video(chat_id, connection_id, user_id, session_id)
            if event:
                process_uploaded_resource(event, chat_id, user_id, session_id)
        elif option == "4":
            event = upload_gif(chat_id, connection_id, user_id, session_id)
            if event:
                process_uploaded_resource(event, chat_id, user_id, session_id)
        elif option == "5":
            event = upload_audio(chat_id, connection_id, user_id, session_id)
            if event:
                process_uploaded_resource(event, chat_id, user_id, session_id)
        else:
            print("Invalid option. Please choose 1, 2, 3, 4, 5, or 6.")


def handle_auth(user_id):
    """Handle authorization options."""
    while True:
        print("\nAuthorization Options:")
        print("1. Spotify Authorization")
        print("2. Notion Authorization")
        print("3. Miro Authorization")
        print("4. GitHub Authorization")
        print("5. GSuite Authorization")
        print("6. Slack Authorization")
        print("7. GitLab Authorization")
        print("8. Back to Chat")

        option = input("Choose an option (1/2/3/4/5/6/7/8): ").strip()

        if option == "8":
            print("Returning to the chat.")
            return

        if option == "1":
            try:
                grant_spotify_authorization(user_id)
                print("Spotify authorization completed successfully.")
            except Exception as e:
                print(f"Error during Spotify authorization: {e}")
        elif option == "2":
            try:
                grant_notion_authorization(user_id)
                print("Notion authorization completed successfully.")
            except Exception as e:
                print(f"Error during Notion authorization: {e}")
        elif option == "3":
            try:
                grant_miro_authorization(user_id)
                print("Miro authorization completed successfully.")
            except Exception as e:
                print(f"Error during Miro authorization: {e}")
        elif option == "4":
            try:
                grant_github_authorization(user_id)
                print("GitHub authorization completed successfully.")
            except Exception as e:
                print(f"Error during GitHub authorization: {e}")
        elif option == "5":
            try:
                grant_gsuite_authorization(user_id)
                print("GSuite authorization completed successfully.")
            except Exception as e:
                print(f"Error during GSuite authorization: {e}")
        elif option == "6":
            try:
                grant_slack_authorization(user_id)
                print("Slack authorization completed successfully.")
            except Exception as e:
                print(f"Error during Slack authorization: {e}")
        elif option == "7":
            try:
                grant_gitlab_authorization(user_id)
                print("GitLab authorization completed successfully.")
            except Exception as e:
                print(f"Error during GitLab authorization: {e}")
        else:
            print("Invalid option. Please choose 1, 2, 3, 4, 5, 6, 7, or 8.")


def handle_settings():
    """Handle user settings."""
    global user_settings
    while True:
        print("\nSettings:")
        print(
            f"1. Comprehensive Web Search: {'Enabled' if user_settings['comprehensive_web_search'] else 'Disabled'}"
        )
        print("2. Back to Chat")

        option = input("Choose an option (1/2): ").strip()

        if option == "2":
            print("Returning to the chat.")
            return

        if option == "1":
            choice = input("Enable Comprehensive Web Search? (y/n): ").strip().lower()
            if choice == "y":
                user_settings["comprehensive_web_search"] = True
                print("Comprehensive Web Search: Enabled")
            elif choice == "n":
                user_settings["comprehensive_web_search"] = False
                print("Comprehensive Web Search: Disabled")
            else:
                print("Invalid input. Please enter 'y' or 'n'.")
        else:
            print("Invalid option. Please choose 1 or 2.")


def upload_document(chat_id, connection_id, user_id, session_id):
    """Upload a document and ask a question about it."""
    while True:
        print("\nUpload Document Options:")
        print("1. PDF")
        print("2. TXT")
        print("3. DOCX")
        print("4. Exit")

        option = input("Choose an option (1/2/3/4): ").strip()

        if option == "4":
            print("Exiting upload section.")
            break

        if option not in ["1", "2", "3"]:
            print("Invalid option. Please choose 1, 2, 3, or 4.")
            continue

        file_path = input("Enter the full path of the document: ").strip()
        if not file_path:
            print("File path cannot be empty.")
            continue

        _, file_ext = os.path.splitext(file_path)
        file_ext = file_ext.lower().lstrip(".")

        message = input(
            "Enter your message/question about the document (press Enter to use default message): "
        ).strip()
        if not message:
            message = (
                "Can you provide a detailed overview of the content in this document?"
            )

        try:
            with open(file_path, "rb") as file:
                file_blob = file.read()
                resource_file_name = f"{uuid.uuid4()}.{file_ext}"
                upload_file_to_s3(file_blob, "documents", resource_file_name)

                # Prepare the event object
                event = {
                    "connectionId": connection_id,
                    "body": {
                        "message": message,
                        "message_id": str(uuid.uuid4()),
                        "isTestRun": True,
                        "performComprehensiveWebSearch": user_settings[
                            "comprehensive_web_search"
                        ],
                        "resource_upload": True,
                        "resource_type": "document",
                        "resource_file_name": resource_file_name,
                    },
                }

                return event
        except FileNotFoundError:
            print(f"File not found: {file_path}")
        except IOError as e:
            print(f"Error reading file: {e}")


def upload_image(chat_id, connection_id, user_id, session_id):
    """Upload an image and return the event for the image."""
    file_path = input("Enter the full path of the image file: ").strip()

    if not file_path:
        print("File path cannot be empty.")
        return None

    _, file_ext = os.path.splitext(file_path)
    file_ext = file_ext.lower().lstrip(".")

    message = input(
        "Enter your message/question about the image (press Enter to use default message): "
    ).strip()
    if not message:
        message = "Can you give a detailed overview of the content in this resource?"

    try:
        with open(file_path, "rb") as file:
            file_blob = file.read()
            image_id = f"{uuid.uuid4()}.{file_ext}"
            resource_link = upload_file_to_s3(file_blob, "images", image_id)

            # Prepare the event object
            event = {
                "connectionId": connection_id,
                "body": {
                    "message": message,
                    "message_id": str(uuid.uuid4()),
                    "isTestRun": True,
                    "performComprehensiveWebSearch": user_settings[
                        "comprehensive_web_search"
                    ],
                    "resource_upload": True,
                    "resource_type": "image",
                    "resource_file_name": image_id,
                    "resource_link": resource_link,
                },
            }

            return event
    except FileNotFoundError:
        print(f"File not found: {file_path}")
    except IOError as e:
        print(f"Error reading file: {e}")


def upload_gif(chat_id, connection_id, user_id, session_id):
    """Upload gif and return the event for the gif."""
    file_path = input("Enter the full path of the gif file: ").strip()

    if not file_path:
        print("File path cannot be empty.")
        return None

    _, file_ext = os.path.splitext(file_path)
    file_ext = file_ext.lower().lstrip(".")

    message = input(
        "Enter your message/question about the gif (press Enter to use default message): "
    ).strip()
    if not message:
        message = "Can you give a detailed overview of the content in this resource?"

    try:
        with open(file_path, "rb") as file:
            file_blob = file.read()
            gif_id = f"{uuid.uuid4()}.{file_ext}"
            resource_link = upload_file_to_s3(file_blob, "gif", gif_id)
            # image_id = upload_image_for_processing(
            #     chat_id=chat_id,
            #     user_id=user_id,
            #     session_id=session_id,
            #     image_bytes=file_blob,
            # )["id"]

            # Prepare the event object
            event = {
                "connectionId": connection_id,
                "body": {
                    "message": message,
                    "message_id": str(uuid.uuid4()),
                    "isTestRun": True,
                    "performComprehensiveWebSearch": user_settings[
                        "comprehensive_web_search"
                    ],
                    "resource_upload": True,
                    "resource_type": "gif",
                    "resource_file_name": gif_id,
                    "resource_link": resource_link,
                },
            }

            return event
    except FileNotFoundError:
        print(f"File not found: {file_path}")
    except IOError as e:
        print(f"Error reading file: {e}")


def upload_audio(chat_id, connection_id, user_id, session_id):
    """Upload audio and return the event for the audio."""
    file_path = input("Enter the full path of the audio file: ").strip()

    if not file_path:
        print("File path cannot be empty.")
        return None

    _, file_ext = os.path.splitext(file_path)
    file_ext = file_ext.lower().lstrip(".")

    message = input(
        "Enter your message/question about the audio (press Enter to use default message): "
    ).strip()
    if not message:
        message = "Can you give a detailed overview of the content in this resource?"

    try:
        with open(file_path, "rb") as file:
            file_blob = file.read()
            audio_id = f"{uuid.uuid4()}.{file_ext}"
            resource_link = upload_file_to_s3(file_blob, "audio", audio_id)
            # image_id = upload_image_for_processing(
            #     chat_id=chat_id,
            #     user_id=user_id,
            #     session_id=session_id,
            #     image_bytes=file_blob,
            # )["id"]

            # Prepare the event object
            event = {
                "connectionId": connection_id,
                "body": {
                    "message": message,
                    "message_id": str(uuid.uuid4()),
                    "isTestRun": True,
                    "performComprehensiveWebSearch": user_settings[
                        "comprehensive_web_search"
                    ],
                    "resource_upload": True,
                    "resource_type": "audio",
                    "resource_file_name": audio_id,
                    "resource_link": resource_link,
                },
            }

            return event
    except FileNotFoundError:
        print(f"File not found: {file_path}")
    except IOError as e:
        print(f"Error reading file: {e}")


def upload_video(chat_id, connection_id, user_id, session_id):
    """Upload a video and return the event for the video."""
    file_path = input("Enter the full path of the video file: ").strip()

    if not file_path:
        print("File path cannot be empty.")
        return None

    _, file_ext = os.path.splitext(file_path)
    file_ext = file_ext.lower().lstrip(".")

    message = input(
        "Enter your message/question about the video (press Enter to use default message): "
    ).strip()
    if not message:
        message = "Can you give a detailed overview of the content in this resource?"

    try:
        with open(file_path, "rb") as file:
            file_blob = file.read()
            video_id = f"{uuid.uuid4()}.{file_ext}"
            resource_link = upload_file_to_s3(file_blob, "videos", video_id)
            # video_id = upload_video_for_processing(
            #     chat_id=chat_id,
            #     user_id=user_id,
            #     session_id=session_id,
            #     video_bytes=file_blob,
            # )["id"]

            # Prepare the event object
            event = {
                "connectionId": connection_id,
                "body": {
                    "message": message,
                    "message_id": str(uuid.uuid4()),
                    "isTestRun": True,
                    "performComprehensiveWebSearch": user_settings[
                        "comprehensive_web_search"
                    ],
                    "resource_upload": True,
                    "resource_type": "video",
                    "resource_file_name": video_id,
                    "resource_link": resource_link,
                },
            }
            return event
    except FileNotFoundError:
        print(f"File not found: {file_path}")
    except IOError as e:
        print(f"Error reading file: {e}")


def get_audio_url():
    print("Please enter the audio URL")
    # audio_url = input()
    audio_url = "https://talk-mode.s3.us-east-1.amazonaws.com/audio/unrelated_audio.mp3"
    return audio_url.strip()


def process_uploaded_resource(event, chat_id, user_id, session_id):
    """Process the uploaded resource and call chat_websocket_handler with the event."""
    print("Processing uploaded resource...")

    try:
        response = sync_chat_websocket_handler(event, None)
        response_body = json.loads(response["body"])

        if response_body:
            print(
                format_message(
                    "doe", response_body["response"], event["body"]["message_id"]
                )
            )
            conversation_history.append(
                {"role": "User", "content": event["body"]["message"]}
            )
            conversation_history.append(
                {"role": "Assistant", "content": response_body["response"]}
            )

            play_spotify_audio(
                response_body["url_to_stream_spotify_audio_on_user_device"]
            )
            print("Continuing the chat...")
            # Continue the chat after processing the resource
            chat_with_doe(
                connection_id=event["connectionId"],
                chat_id=chat_id,
                user_id=user_id,
                session_id=session_id,
            )
        else:
            print("Failed to get a valid response from Doe.")
    except Exception as e:
        print(f"Error processing uploaded resource: {e}")


def call_authenticate_chat_websocket(event):
    """Call the authenticate_chat_websocket Lambda function directly."""
    connection_id = str(uuid.uuid4())
    event["requestContext"] = {"connectionId": connection_id}

    try:
        response = authenticate_chat_websocket_handler(event, None)
        return response
    except Exception as e:
        print(f"Error calling authenticate_chat_websocket Lambda function: {e}")
        return None


def create_new_or_continue_chat(user_id, session_id, chat_id=None):
    """Create a new chat or continue an existing one."""
    if chat_id:
        print(f"Continuing chat with ID: {chat_id}")
    else:
        print("Creating a new chat...")
        event = {
            "params": {
                "header": {
                    "user_id": user_id,
                    "session_id": session_id,
                }
            },
            "body-json": {"title": "New CLI Chat"},
        }

        try:
            response = create_new_chat_handler(event, None)
            print("response: ", response)
            body = json.loads(response["body"])
            chat_id = body.get("id", None)
            print(f"New chat created with ID: {chat_id}")
        except Exception as e:
            print("Error creating new chat:", e)
            return

    auth_event = {
        "headers": {
            "user_id": user_id,
            "session_id": session_id,
        },
        "queryStringParameters": {"chat_id": chat_id},
    }

    try:
        auth_response = call_authenticate_chat_websocket(auth_event)
        body = json.loads(auth_response["body"])
        connection_id = body["connection_id"]
        chat_with_doe(
            connection_id=connection_id,
            chat_id=chat_id,
            user_id=user_id,
            session_id=session_id,
        )
    except Exception as e:
        print("Error in create_new_or_continue_chat:", e)


def main():
    """
    Main function to run the CLI interface.

    This function handles the command line interface for the Doe chatbot.
    It allows users to start a new chat, continue an existing chat, or exit the CLI.

    Commands:
    - doe: Start the chatbot interface.
    - default: Use default user ID and session ID.
    - option: Choose menu option (1=New Chat, 2=Continue Chat)
    """
    parser = argparse.ArgumentParser(description="Doe CLI Interface")
    parser.add_argument(
        "command", help="Command to run: 'doe' to start the chatbot interface."
    )
    parser.add_argument(
        "-D",
        "--default",
        action="store_true",
        help="Use default user ID and session ID",
    )
    parser.add_argument(
        "--option", help="Choose menu option (1=New Chat, 2=Continue Chat)"
    )

    args = parser.parse_args()

    if args.command == "doe":
        # Set default values for user_id and session_id
        default_user_id = "jordan"
        default_session_id = "jordansession"

        if args.default:
            print(
                f"Using default user ID and session ID: {default_user_id} and {default_session_id}"
            )
            user_id = default_user_id
            session_id = default_session_id
        else:
            # Prompt the user, using defaults if they press Enter without typing anything
            user_id = (
                input(f"Enter your User ID (default: {default_user_id}): ").strip()
                or default_user_id
            )
            session_id = (
                input(
                    f"Enter your User Session (default: {default_session_id}): "
                ).strip()
                or default_session_id
            )

        if args.option:
            if args.option == "1":
                create_new_or_continue_chat(user_id, session_id, chat_id=None)
            elif args.option == "2":
                chat_id = input("Enter the chat ID to continue: ").strip()
                create_new_or_continue_chat(user_id, session_id, chat_id=chat_id)
            else:
                print(
                    "Invalid option. Please use 1 for New Chat or 2 for Continue Chat"
                )
        else:
            while True:
                print("\nMain Menu:")
                print("1. Start New Chat")
                print("2. Continue Existing Chat")
                print("3. Exit")

                option = input("Choose an option (1/2/3): ").strip()

                if option == "1":
                    create_new_or_continue_chat(user_id, session_id, chat_id=None)
                elif option == "2":
                    chat_id = input("Enter the chat ID to continue: ").strip()
                    create_new_or_continue_chat(user_id, session_id, chat_id=chat_id)
                elif option == "3":
                    print("Exiting the CLI.")
                    break
                else:
                    print("Invalid option. Please choose 1, 2, or 3.")
    else:
        print("Invalid command. Use 'doe' to start the chatbot interface.")


if __name__ == "__main__":
    main()
