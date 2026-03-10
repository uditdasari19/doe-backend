import boto3
import uuid
from enum import Enum, auto

class SupportedLanguage(Enum):
    """Enum representing supported programming languages"""
    PYTHON = "python"
    JAVA = "java" 
    C = "c"
    COQ="coq"
    LEAN="lean"
    MATHEMATICA="mathematica"


def upload_code_to_s3(generated_code, language:SupportedLanguage, file_name=str(uuid.uuid4())):
    """
    Upload code to S3 and return the URL.
    
    Args:
        generated_code (str): The code content to upload
        language (str): Programming language identifier (e.g., 'python', 'c', 'coq', etc.)
        
    Returns:
        str: The S3 URL of the uploaded code, or None if upload fails
    """
    bucket_name = "llm-generated-code"
    
    s3_key = f"{language}/{file_name}.txt"

    return upload_text_to_s3(generated_code, bucket_name, file_path=s3_key)
    
def upload_text_to_s3(text, bucket_name, file_path):
    s3_client = boto3.client("s3")

    if not file_path:
        file_path = str(uuid.uuid4()) + ".txt"

    try:
        s3_client.put_object(
            Bucket=bucket_name,
            Key=file_path,
            Body=text
        )
        url = f"https://{bucket_name}.s3.amazonaws.com/{file_path}"
        print(f"Uploaded text to s3, url: {str(url)}")
        return url
    except Exception as e:
        print(f"Failed to upload code to S3: {str(e)}")
        return None

def upload_blob_to_s3(file_data, bucket_name, folder_name, file_name):
    """
    Upload binary data to S3.
    
    Args:
        file_data (bytes): The binary content to upload
        bucket_name (str): Name of the S3 bucket
        folder_name (str): Folder path in the bucket
        file_name (str): Name of the file
        
    Returns:
        str: The S3 url of the uploaded file
    """
    s3_client = boto3.client("s3")
    s3_key = f"{folder_name}/{file_name}"
    s3_url= f"https://{bucket_name}.s3.amazonaws.com/{s3_key}"
    
    try:
        s3_client.put_object(
            Bucket=bucket_name,
            Key=s3_key,
            Body=file_data
        )
        return s3_url
    except Exception as e:
        print(f"Failed to upload blob to S3: {str(e)}")
        raise 