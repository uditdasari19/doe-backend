import assemblyai as aai
import boto3
import requests
import uuid
import os
from typing import Optional
from botocore.exceptions import NoCredentialsError
from .base_router import MediaRouter


ASSEMBLY_AI_API_KEY = os.getenv("ASSEMBLY_AI_API_KEY")
# Initialize S3 client
s3_client = boto3.client("s3")

import urllib.parse

def parse_s3_url(s3_url):
    s3_url = urllib.parse.unquote_plus(s3_url.replace("https://", ""))
    parts = s3_url.split("/")
    bucket_name = parts[0].split(".")[0]
    object_key = "/".join(parts[1:])
    return bucket_name, object_key

class AudioRouter(MediaRouter):
    def can_handle(self, url: str, content_type: str) -> bool:
        """Check if the URL or content type corresponds to an audio file."""
        return (
            "audio" in content_type
            or any(ext in url.lower() for ext in [".mp3", ".wav", ".m4a", ".flac"])
        )

    def download_resource(self, url: str) -> Optional[str]:
        """Download audio file based on the URL and return the file path."""
        print(url)
        unique_id = str(uuid.uuid4())
        file_extension = url.split(".")[-1].lower()
        audio_path = f"/tmp/{unique_id}.{file_extension}"

        if url.startswith("https://") and "s3" in url:
            return self._download_from_s3(url, audio_path)
        else:
            return self._download_from_url(url, audio_path)

    def _download_from_url(self, url: str, local_path: str) -> Optional[str]:
        """Download an audio file from a general URL."""
        try:
            response = requests.get(url)
            response.raise_for_status()
            with open(local_path, "wb") as file:
                file.write(response.content)
            return local_path
        except Exception as e:
            print(f"Error downloading audio file: {str(e)}")
            return None

    def _download_from_s3(self, s3_url: str, local_path: str) -> Optional[str]:
        try:
            bucket_name, object_key = parse_s3_url(s3_url)
            print(f"Attempting to download from bucket: {bucket_name}, object key: {object_key}")
            with open(local_path, "wb") as file:
                s3_client.download_fileobj(bucket_name, object_key, file)
            return local_path
        except NoCredentialsError:
            print("Error: AWS credentials not found.")
            return None
        except Exception as e:
            print(f"Error downloading from S3: {str(e)}")
            return None

    def process_content(self, content_path: str, url: str) -> Optional[str]:
        """Transcribe the audio file and return the transcription."""
        return self._transcribe_audio(content_path)

    def fetch_metadata(self, content_path: str, url: str) -> Optional[dict]:
        """Fetch metadata for the audio file."""
        try:
            return {"file_size": os.path.getsize(content_path)}
        except Exception as e:
            print(f"Error fetching metadata: {str(e)}")
            return None

    def _transcribe_audio(self, file_path: str) -> Optional[str]:
        
        def create_transcription_config():
            """
            Creates a transcription configuration with PII redaction policies applied.
            
            Args:
                redaction_substitution (str): Substitution policy for PII redaction. Default is 'hash'.
                
            Returns:
                aai.TranscriptionConfig: Configured transcription settings with PII redaction.
            """
            # Define all PII redaction policies
            pii_policies = [
                aai.PIIRedactionPolicy.account_number,
                aai.PIIRedactionPolicy.banking_information,
                aai.PIIRedactionPolicy.credit_card_cvv,
                aai.PIIRedactionPolicy.credit_card_expiration,
                aai.PIIRedactionPolicy.credit_card_number,
                aai.PIIRedactionPolicy.healthcare_number,
                aai.PIIRedactionPolicy.ip_address,
                aai.PIIRedactionPolicy.medical_condition,
                aai.PIIRedactionPolicy.medical_process,
                aai.PIIRedactionPolicy.passport_number,
                aai.PIIRedactionPolicy.password,
                aai.PIIRedactionPolicy.religion,
                aai.PIIRedactionPolicy.us_social_security_number,
            ]

            # Create the transcription configuration
            config = (
                aai.TranscriptionConfig(
                    speaker_labels=True,   # Enable speaker labeling
                    #sentiment_analysis=True, # Enable sentiment analysis
                    #summarization=True,      # Enable summarization
                    #summary_model=aai.SummarizationModel.informative, # Set summary model
                    #summary_type=aai.SummarizationType.bullets        # Set summary type
                )
                .set_redact_pii(
                    policies=pii_policies,
                    substitution=aai.PIISubstitutionPolicy.hash,
                )
            )
            return config

        """Transcribes an audio file using the AssemblyAI SDK."""
        aai.settings.api_key = ASSEMBLY_AI_API_KEY

        # Initialize the transcriber
        transcriber = aai.Transcriber()

        # Define the transcription configuration
        config = create_transcription_config()

        try:
            print("Uploading and transcribing audio file...")
            transcript = transcriber.transcribe(file_path, config)
            # print(transcript.utterances)
            return {"text": transcript.text, "utterances": transcript.utterances}
        except FileNotFoundError:
            print(f"Error: File not found at {file_path}. Please check the path and try again.")
            return None
        except Exception as e:
            print(f"An error occurred: {e}")
            return None

# Example usage
# if __name__ == "__main__":
#     audio_router = AudioRouter()
#     source_url = input("Enter the URL of your audio file (S3 or direct URL): ").strip()

#     if audio_router.can_handle(source_url, "audio/mpeg"):
#         result = audio_router.process(source_url)
#         print("Processing Result:", result)
#     else:
#         print("The provided URL cannot be handled as an audio file.")
