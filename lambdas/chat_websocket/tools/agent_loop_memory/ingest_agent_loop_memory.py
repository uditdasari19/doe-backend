from langchain_core.tools import tool
from pinecone import Pinecone
import os
from pinecone_utils.get_chunked_vectors import get_chunked_vectors

pc = Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))
index = pc.Index("document-memory")

ROOT_NAMESPACE = "root"


def ingest_agent_loop_memory(context: str, agent_loop_id: str, source_url: str = None):

    print("ingesting agent loop memory")
    """

    Parameters:
    context (str): The agent loop context to be ingested.
    agent_loop_id (str): The agent loop id to be ingested.
    source_url (str): The source url to be ingested."""

    vectors = get_chunked_vectors(context)
    try:
        # Update each vector with agent_loop_id before upserting
        for vector in vectors:
            vector["metadata"]["agent_loop_id"] = agent_loop_id
            if source_url:
                vector["metadata"]["source_url"] = source_url
        index.upsert(
            vectors=vectors,
            namespace=ROOT_NAMESPACE,
        )
    except Exception as e:
        print("Error ingesting agent loop memory: ", e)
        return str(e)
    return "Agent loop memory ingested successfully."


if __name__ == "__main__":
    # Example usage
    test_user_id = "user_123"
    test_context = """
    User inquired about web development frameworks.
    Agent discussed popular options like React, Angular and Vue.js.
    Conversation covered frontend vs backend development.
    User asked for recommendations on learning resources.
    """
    test_agent_loop_id = "loop_456"

    ingest_agent_loop_memory(test_user_id, test_context, test_agent_loop_id)
