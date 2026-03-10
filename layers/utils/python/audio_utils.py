import boto3
from botocore.exceptions import BotoCoreError, ClientError
import assemblyai as aai


def text_to_speech(text, output_format="mp3", voice_id="Joanna"):
    # Initialize the boto3 client for Polly
    polly_client = boto3.client("polly")

    try:
        # Request speech synthesis
        response = polly_client.synthesize_speech(
            Text=text, OutputFormat=output_format, VoiceId=voice_id
        )

        # Check if the response contains an audio stream and return it as bytes
        if "AudioStream" in response:
            audio_stream = response["AudioStream"].read()
            return audio_stream
        else:
            raise Exception("Could not stream audio")
    except (BotoCoreError, ClientError) as error:
        raise Exception("Error calling Amazon Polly: " + str(error))


def speech_to_text(audio_data):
    # Replace with your API key
    aai.settings.api_key = "cc7260ba68e54f73b8747b011bee964b"

    transcriber = aai.Transcriber()

    try:
        # Transcribe the audio data
        transcript = transcriber.transcribe(data=audio_data)

        if transcript.status == aai.TranscriptStatus.error:
            print(f"Error: {transcript.error}")
            return transcript.error
        else:
            print(f"Transcription: {transcript.text}")
            return transcript.text

    except Exception as e:
        print(f"Exception occurred: {str(e)}")
        return str(e)
