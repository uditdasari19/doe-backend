import base64
import json


def save_audio_from_response(response_file, output_audio_file):
    with open(response_file, "r") as f:
        response = json.load(f)

    if response.get("statusCode") == 200 and response.get("isBase64Encoded"):
        audio_base64 = response.get("body")
        audio_bytes = base64.b64decode(audio_base64)

        with open(output_audio_file, "wb") as audio_file:
            audio_file.write(audio_bytes)
        print(f"Audio saved as {output_audio_file}")
    else:
        print("Invalid response or no audio data")


# Example usage
response_file = (
    "/Users/uditdasari/projects/doe-backend/lambdas/chat_websocket/output.json"
)
output_audio_file = "/Users/uditdasari/Desktop/generated_response.mp3"
save_audio_from_response(response_file, output_audio_file)
