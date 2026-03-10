from langchain_core.tools import tool
from pinecone import Pinecone
import os
from get_vector_embeddings import get_vector_embeddings
from pinecone.exceptions import PineconeApiAttributeError
from pinecone_utils.get_or_create_pinecone_index import get_or_create_pinecone_index

pc = Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))
index = pc.Index("document-memory")

ROOT_NAMESPACE = "root"


def retrieve_agent_loop_memory(query: str, agent_loop_id: str):
    """
    Parameters:
    query (str): The query to search for in the agent loop memory.
    agent_loop_id (str): The agent loop id to search for in the agent loop memory."""
    vector = get_vector_embeddings(query)
    try:
        results = index.query(
            vector=vector,
            top_k=5,
            namespace=ROOT_NAMESPACE,
            include_metadata=True,
            filter={"agent_loop_id": {"$eq": agent_loop_id}},
        )
    except PineconeApiAttributeError as e:
        print("PineconeApiAttributeError: ", e)
        return "No agent loop memory found for this user."
    except Exception as e:
        print("Retrieving agent loop memory error: ", e)
        return str(e)

    if len(results.get("matches", [])) == 0:
        return "No agent loop memory found for this context for this user."

    response = "Here are the context chunks from agent loop memory: \n"
    for result in results["matches"]:
        if result["score"] > 0.3:
            text = result["metadata"]["text"]
            if "source_url" in result["metadata"]:
                source_url = result["metadata"]["source_url"]
            else:
                source_url = "Unknown"
            response = response + "Chunk[" + source_url + "]: " + text + "\n"
    return response


if __name__ == "__main__":
    # Example usage matching the test data from ingest
    test_query = "What was discussed about development frameworks?"
    test_agent_loop_id = "loop_456"

    result = retrieve_agent_loop_memory(test_query, test_agent_loop_id)
    print("\nRetrieval Results:")
    print(result)
