from langchain_core.tools import tool
from pinecone import Pinecone
import os
from get_vector_embeddings import get_vector_embeddings
from pinecone.exceptions import PineconeApiAttributeError
from langchain_core.runnables import RunnableConfig

pc = Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))
index = pc.Index("archival-memory")


@tool
def retrieve_archival_memory(
    user_id: str, query: str, config: RunnableConfig = None
):
    """Retrieves archival memory for a specified user.
    Retrieves context information from the archival memory.
    This method is used to access static, long-term memory that holds unchanging or infrequently changing information, such as historical facts, organizational policies, or foundational knowledge.
    It returns the most relevant piece of archival memory related to the provided query, allowing the chatbot to provide contextually rich and accurate responses.

    Parameters:
    user_id (str): User Id for the user
    query (str): The query to search for in the archival memory."""

    print("Retrieving archival memory tool called")
    vector = get_vector_embeddings(query)
    try:
        results = index.query(
            vector=vector, top_k=3, namespace=user_id, include_metadata=True
        )
    except PineconeApiAttributeError as e:
        return "No archival memory found for this user."
    except Exception as e:
        print("Retrieving archival memory error: ", e)
        return str(e)

    if len(results.get("matches", [])) == 0:
        return "No archival memory found for this context for this user."

    response = "Here are the context chunks from archival memory: \n"
    for result in results["matches"]:
        if result["score"] > 0.6:
            text = result["metadata"]["text"]
            print("Text retrieved from archival memory: ", text)
            response = response + "Chunk: " + text + "\n"
    return response
