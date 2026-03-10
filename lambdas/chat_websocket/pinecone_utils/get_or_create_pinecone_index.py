from pinecone import Pinecone
import os
from time import sleep


def get_or_create_pinecone_index(
    index_name: str,
    dimension: int = 1536,  # default for OpenAI's text-embedding-ada-002
    metric: str = "cosine",
    region: str = "us-east-1",  # Changed to correct region format
) -> None:
    """
    Gets an existing Pinecone index or creates it if it doesn't exist.

    Args:
        index_name: Name of the index to create/retrieve
        dimension: Vector dimension (depends on embedding model)
        metric: Distance metric for vector similarity
        region: AWS region for serverless deployment (free tier supports us-east-1)

    Returns:
        Pinecone index object
    """
    pc = Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))

    # Check if index already exists
    if index_name in pc.list_indexes().names():
        print(f"Index '{index_name}' already exists. Retrieving...")
        return pc.Index(index_name)

    # Create new index
    print(f"Creating new index '{index_name}'...")
    pc.create_index(
        name=index_name,
        dimension=dimension,
        metric=metric,
        spec={"serverless": {"cloud": "aws", "region": region}},
    )

    # Wait for index to be ready
    while not pc.describe_index(index_name).status["ready"]:
        print("Waiting for index to be ready...")
        sleep(5)

    return pc.Index(index_name)
