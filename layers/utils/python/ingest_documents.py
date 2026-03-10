from typing_extensions import deprecated
from config import ZEP_CLOUD_KEY
from zep_cloud.client import Zep


@deprecated(reason="Use ingest_document_memory instead")
def ingest_document(collection_id: str, user_id: str, file_blob, file_ext, file_name):
    """
    This function can be used to add a document to the given collection_id and ingest the document into a vector store.
    Parameters:
        collection_id (str): A unique identifier to identify the collection to which the current document should be added.
    """
    client = Zep(
        api_key=ZEP_CLOUD_KEY,
    )
    if file_ext == "txt":
        data = file_blob.decode("utf-8")
    elif file_ext == "pdf":
        from document_utils import extract_text_from_pdf_blob

        data = extract_text_from_pdf_blob(file_blob)
    elif file_ext == "docx":
        from document_utils import extract_text_from_docx_blob

        data = extract_text_from_docx_blob(file_blob)
    else:
        raise ValueError(f"Unsupported file extension: {file_ext}")
    print("extracted content from the file: ", data)
    if data == "":
        print(f"WARNING: No data found in the file: {file_name}")
        return
    from langchain_core.documents.base import Document

    document = Document(page_content=data)
    # Split
    from langchain.text_splitter import RecursiveCharacterTextSplitter

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=400, chunk_overlap=200)
    all_splits = text_splitter.split_documents([document])
    print(f"Adding {len(all_splits)} documents to {collection_id}...")
    from zep_cloud import CreateDocumentRequest

    documents = [
        CreateDocumentRequest(
            content=chunk.page_content,
            metadata={
                "user_id": user_id,
                "file_name": file_name,
            },
        )
        for chunk in all_splits
    ]
    print(
        client.document.add_documents(collection_name=collection_id, request=documents)
    )
    print(f"Added {len(all_splits)} documents to {collection_id}...")
