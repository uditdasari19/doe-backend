from datetime import datetime, timezone
from io import BytesIO
import uuid
import boto3
import fitz
from botocore.exceptions import ClientError
import openai, base64, re
# from lambdas.chat_websocket.tools.web_search.utils.image_context_extractor import describe_image_from_data

BUCKET_NAME = "doeusersdocuments"
FOLDER_NAME = "root"

dynamodb = boto3.resource("dynamodb")
docs_table_name = "Document"
docs_dynamodb_client = dynamodb.Table(docs_table_name)

client = openai.OpenAI()

def create_new_document(chat_id, file_name):
    # Get the current time in ISO 8601 format with UTC timezone
    current_time = datetime.now(timezone.utc).isoformat()
    # Generate a unique identifier for Id
    id = uuid.uuid4()
    # Define the new doc item
    new_document_item = {
        "id": str(id),
        "timestamp": str(current_time),
        "bucket_name": str(BUCKET_NAME),
        "file_name": str(file_name),
        "folder_name": str(FOLDER_NAME),
        "chat_id": chat_id,
    }
    # Put the item into the table
    try:
        response = docs_dynamodb_client.put_item(Item=new_document_item)
        return new_document_item
    except ClientError as e:
        print(e.response["Error"]["Message"])


def upload_blob_to_s3(file_name, file_data):
    # Create an S3 client
    s3_client = boto3.client("s3")

    # Create a file-like object from the bytes
    file_like_object = BytesIO(file_data)

    # Construct the full key for the S3 object
    s3_key = f"{FOLDER_NAME}/{file_name}"

    # Upload the file-like object to S3
    s3_client.upload_fileobj(file_like_object, BUCKET_NAME, s3_key)

    print(f"File uploaded to s3://{BUCKET_NAME}/{s3_key}")


def extract_text_from_pdf_blob(file_blob):
    try:
        print("reached doc_utils 57")
        from PyPDF2 import PdfReader

        print("reached doc_utils 59")
        text = ""

        import io

        print("reached doc_utils 63")
        # Convert bytes to a file-like object
        file_like_object = io.BytesIO(file_blob)
        print("reached doc_utils 66")

        # Create PdfReader instance from the file-like object
        pdf_reader = PdfReader(file_like_object)
        print("reached doc_utils 70")

        for page in pdf_reader.pages:
            text += (
                page.extract_text() or ""
            )  # Handle case where extract_text() might return None
        print("reached doc_utils 76")
        return text
    except Exception as e:
        print(f"Error extracting text from PDF: {e}")
        return ""


def extract_text_from_docx_blob(file_blob):
    try:
        print("reached doc_utils 80")
        from docx import Document

        print("reached doc_utils 82")
        text = ""
        doc = Document(BytesIO(file_blob))
        print("reached doc_utils 85")
        for para in doc.paragraphs:
            print("reached doc_utils 87")
            text += para.text + "\n"
            print("reached doc_utils 89")

        print("reached doc_utils 91")
        return text
    except Exception as e:
        print(f"Error extracting text from DOCX: {e}")
        return ""


def retrieve_file_from_s3(file_name):
    # Initialize the S3 client
    s3_client = boto3.client("s3")

    s3_key = f"{FOLDER_NAME}/{file_name}"

    try:
        # Fetch the file from S3
        response = s3_client.get_object(Bucket=BUCKET_NAME, Key=s3_key)

        # Read the content of the file as a blob
        file_content = response["Body"].read()
        return file_content

    except Exception as e:
        # Print the error for logging purposes
        print(f"Error fetching file from S3: {e}")

        # Raise the error to propagate it up
        raise RuntimeError(f"Failed to retrieve file from S3: {e}")




def extract_images_from_pdf(file_blob):
    """
    Extracts images from a PDF blob (binary data).

    Parameters:
    file_blob (bytes): PDF file data as bytes.

    Returns:
    list[dict]: A list of dictionaries containing image metadata and binary data.
    """
    try:
        pdf_document = fitz.open(stream=file_blob, filetype="pdf")
        image_data = []

        for page_num in range(pdf_document.page_count):
            page = pdf_document.load_page(page_num)

            for img_index, img in enumerate(page.get_images(full=True)):
                xref = img[0]  # Image reference ID
                base_image = pdf_document.extract_image(xref)
                image_bytes = base_image["image"]  # Get image bytes
                width = base_image["width"]
                height = base_image["height"]
                
                # Save image data in a structured format
                image_data.append({
                    "image_data": image_bytes,
                    "width": width,
                    "height": height,
                    "page_number": page_num + 1,  # Page numbers are 1-based
                    "index": img_index
                })

        return image_data

    except Exception as e:
        print(f"Error extracting images from PDF: {e}")
        return []



def extract_image_data_from_pdf(file_blob):
    """
    Main function to process PDF images and describe them from the file blob.

    Parameters:
    file_blob (bytes): PDF file data as bytes.

    Returns:
    list[dict]: List of described image data.
    """
    print("Extracting images...")
    image_data = extract_images_from_pdf(file_blob)
    
    if not image_data:
        print("No images found in the PDF.")
        return []

    print(f"Extracted {len(image_data)} images from the PDF.")
    
    described_images = []
    for idx, image in enumerate(image_data):
        print(f"Describing image {idx + 1}/{len(image_data)}...")
        response = describe_image_from_data(image)
        if response:
            described_images.append({
                    "title": response.get("title", "Untitled"),
                    "description": response.get("description", "No description available")
                })
            
    return described_images


def describe_image_from_data(image_data):
    """
    Describes an image using GPT, given image binary data.

    Parameters:
    image_data (dict): A dictionary containing the binary image data and metadata.

    Returns:
    dict: Updated image data with description from GPT.
    """
    try:
        # Validate input
        if not image_data or "image_data" not in image_data:
            raise ValueError("Invalid image data")

        # Convert binary image data to a base64-encoded string for GPT
        base64_image = base64.b64encode(image_data["image_data"]).decode("utf-8")

        # Construct the GPT prompt with multimodal content
        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text", 
                        "text": "Please analyze this image and provide a structured response. "
                        "Return the response in the following format:\n"
                        "Title: [Concise title summarizing the image]\n"
                        "Description: [Detailed description of the image's content]"
                    },
                    {
                        "type": "image_url", 
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    }
                ]
            }
        ]

        # Call GPT to describe the image
        response = client.chat.completions.create(
            model="gpt-4o-mini",  # Using the more efficient model
            messages=messages
        )

        # Extract the response content
        gpt_response = response.choices[0].message.content
        
        # Parse the GPT response
        structured_output = parse_gpt_response(gpt_response)
        
        # Update the original image data with description
        image_data.update(structured_output)

        return image_data

    except Exception as e:
        print(f"Error describing image: {e}")
        return image_data  # Return original data instead of None
    

def parse_gpt_response(response_text):
    """
    Parses the GPT response to extract title and description.

    Parameters:
    response_text (str): The GPT response containing the structured output.

    Returns:
    dict: A dictionary containing the description from GPT.
    """
    try:
        # Use more robust parsing with regex to extract the description
        title_match = re.search(r"Title:\s*(.+?)(?:\n|$)", response_text, re.IGNORECASE)
        desc_match = re.search(r"Description:\s*(.+)", response_text, re.DOTALL | re.IGNORECASE)

        title = title_match.group(1).strip() if title_match else "Untitled"
        description = desc_match.group(1).strip() if desc_match else "No description available"

        return {
            "title": title,  # Still including title in case you need it later
            "description": description
        }

    except Exception as e:
        print(f"Error parsing GPT response: {e}")
        return {
            "title": "Untitled",  # Default title
            "description": "Could not parse image description."  # Default description
        }