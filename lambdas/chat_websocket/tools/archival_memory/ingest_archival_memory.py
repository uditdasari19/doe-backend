from langchain_core.tools import tool
from pinecone import Pinecone
import os
from get_vector_embeddings import get_vector_embeddings
import time
from langchain_core.runnables import RunnableConfig

pc = Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))
index = pc.Index("archival-memory")


@tool
def ingest_archival_memory(user_id: str, context: str, config: RunnableConfig = None):
    """Ingests archival memory for a specified user.
    Stores static information into the archival memory.
    This method is used to add unchanging or rarely changing content, such as important historical data, policies, or foundational knowledge, ensuring that this information can be referenced reliably in future interactions.

    Parameters:
    user_id (str): User Id for the user
    context (str): The archival context to be ingested."""

    print("Ingesting archival memory tool called")
    vector = get_vector_embeddings(context)
    try:
        index.upsert(
            vectors=[
                {
                    "id": str(time.time()),
                    "values": vector,
                    "metadata": {"text": context},
                }
            ],
            namespace=user_id,
        )
    except Exception as e:
        print("Error ingesting archival memory: ", e)
        return str(e)
    return "Archival memory ingested successfully."
