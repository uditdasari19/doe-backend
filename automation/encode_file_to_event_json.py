import base64
import json


def encode_file_to_event_json(file_path, output_json_path):
    # Read the file content and encode it in base64
    with open(file_path, "rb") as file:
        encoded_file = base64.b64encode(file.read()).decode("utf-8")

    # Prepare the JSON structure
    event_data = {
        "requestContext": {
            "connectionId": "dayaftershazamconnection",
            "routeKey": "receiveMessage",
            "eventType": "CONNECT",
        },
        "params": {
            "header": {"user_id": "user123", "session_id": "session456"},
            "path": {"id": "cJsKveqCoAMCIww=", "file_name": "random.pdf"},
        },
        "body-json": {"file_ext": "docx", "file_bytes": encoded_file},
    }

    # Write the JSON data to the output file
    with open(output_json_path, "w") as json_file:
        json.dump(event_data, json_file, indent=4)

    print(f"Encoded file content has been written to {output_json_path}")


# Example usage
input_file_path = "/Users/uditdasari/Downloads/emily-family.docx"  # Path to the file you want to encode
output_json_path = "/Users/uditdasari/projects/doe-backend/lambdas/upload_documents/event.json"  # Path to the output JSON file

encode_file_to_event_json(input_file_path, output_json_path)
