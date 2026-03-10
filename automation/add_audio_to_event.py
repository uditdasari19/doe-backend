import base64
import json


def encode_audio(file_path):
    """Encode an audio file to Base64."""
    with open(file_path, "rb") as audio_file:
        encoded_audio = base64.b64encode(audio_file.read()).decode("utf-8")
    return encoded_audio


def create_event_json(audio_file_path, output_file_path):
    """Create event.json with Base64-encoded audio data."""
    # Encode the audio file
    encoded_audio = encode_audio(audio_file_path)

    # Prepare the event JSON data
    event_json = {
        "requestContext": {
            "connectionId": "brhUcfSfIAMCEOg=",
            "routeKey": "receiveMessage",
            "eventType": "CONNECT",
        },
        "body": json.dumps({"encoded_audio": encoded_audio}),
    }

    # Write the event JSON data to a file
    with open(output_file_path, "w") as f:
        json.dump(event_json, f, indent=2)

    print(f"Event JSON file created: {output_file_path}")


# File paths
audio_file_path = (
    "/Users/uditdasari/Desktop/faang.mp3"  # Replace with your audio file path
)
output_file_path = (
    "/Users/uditdasari/projects/doe-backend/lambdas/chat_websocket/event.json"
)

# Create the event JSON
create_event_json(audio_file_path, output_file_path)
