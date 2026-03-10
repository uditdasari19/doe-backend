from langchain_core.tools import tool
from pinecone import Pinecone
import os
from document_utils import extract_text_from_pdf_blob, extract_text_from_docx_blob, extract_image_data_from_pdf
from get_vector_embeddings import get_vector_embeddings
import time
from langchain_core.documents.base import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter

# Initialize Pinecone client
pc = Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))
index = pc.Index("document-memory")

def ingest_document_memory(user_id: str, file_blob: str, file_ext: str, file_name: str):
    """Ingests document memory for a specified user.
    Stores content from user-uploaded documents into the memory system.

    Parameters:
    user_id (str): User Id for the user
    file_blob (str): File content in byte format
    file_ext (str): File extension (txt, pdf, docx, etc.)
    file_name (str): Name of the uploaded file
    """

    # Initialize data variable to store content
    data = ""

    # Handle different file types
    if file_ext == "txt":
        # For text files, directly decode the file content
        data = file_blob.decode("utf-8")
    elif file_ext == "pdf":
        # For PDFs, extract both text and image data
        text_data = extract_text_from_pdf_blob(file_blob)
        image_data = extract_image_data_from_pdf(file_blob)

        # Combine text and image descriptions into one string
        data = text_data + "\n\n" + "\n".join([f"Title: {img['title']}\nDescription: {img['description']}" for img in image_data])
    elif file_ext == "docx":
        # For DOCX files, extract text content
        data = extract_text_from_docx_blob(file_blob)
    else:
        raise ValueError(f"Unsupported file extension: {file_ext}")
    
    # Check if data was extracted successfully
    if not data.strip():
        print(f"WARNING: No data found in the file: {file_name}")
        return

    # print("Extracted content from the file:", data)

    # Create a Document object from the extracted data
    document = Document(page_content=data)
    print(document)
    # Split the document into chunks for processing
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    all_splits = text_splitter.split_documents([document])

    print(f"Adding {len(all_splits)} document chunks to memory for user {user_id}...")

    # Upsert each document chunk into Pinecone
    for chunk in all_splits:
        vector = get_vector_embeddings(chunk.page_content)
        index.upsert(
            vectors=[
                {
                    "id": str(time.time()),  # Use timestamp as unique ID
                    "values": vector,
                    "metadata": {
                        "text": chunk.page_content,
                        "document_id": file_name,
                    },
                }
            ],
            namespace=user_id,
        )

    return "Document memory ingested successfully."

