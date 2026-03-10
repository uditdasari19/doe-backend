from langchain_core.tools import tool
from pinecone import Pinecone
import os
from pinecone.exceptions import PineconeApiAttributeError
from get_vector_embeddings import get_vector_embeddings
from typing import Optional
from langchain_core.runnables import RunnableConfig

pc = Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))
index = pc.Index("document-memory")


@tool
def retrieve_document_memory(
    user_id: str,
    query: str,
    document_id: Optional[str] = None,
    config: RunnableConfig = None,
):
    """Retrieves document memory for a specified user.
    Stores content from user-uploaded documents into the memory system.
    This method is used to extract and save important information from uploaded documents, such as reports, manuals, or academic papers, so that the chatbot can access and reference this information in future interactions.

    Parameters:
    user_id (str): User Id for the user
    query (str): The query to search for in the document memory
    document_id (Optional[str]): Optional document ID to filter results by specific document"""
    vector = get_vector_embeddings(query)

    filter_dict = {}
    if document_id:
        filter_dict["document_id"] = document_id

    try:
        results = index.query(
            vector=vector,
            top_k=3,
            namespace=user_id,
            include_metadata=True,
            filter=filter_dict if filter_dict else None,
        )
    except PineconeApiAttributeError as e:
        return "No document memory found for this user."
    except Exception as e:
        return str(e)

    if len(results.get("matches", [])) == 0:
        return "No document memory found for this context for this user."

    response = "Here are the context chunks from document memory: \n"
    for result in results["matches"]:
        response = response + "Chunk: " + result["metadata"]["text"] + "\n"
    return response
