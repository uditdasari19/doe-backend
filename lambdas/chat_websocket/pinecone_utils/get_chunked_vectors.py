import time
from langchain_text_splitters import RecursiveCharacterTextSplitter
from get_vector_embeddings import get_vector_embeddings


def get_chunked_vectors(
    context: str, chunk_size: int = 10000, chunk_overlap: int = 100
) -> list:
    """Split text into chunks and generate vectors for each chunk.

    Parameters:
    context (str): The text to be split and vectorized
    chunk_size (int): Size of each chunk in characters (default: 1000)
    chunk_overlap (int): Number of characters to overlap between chunks (default: 100)

    Returns:
    list: List of dictionaries containing vector data for each chunk
    """
    # Split text into chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
    )
    chunks = text_splitter.split_text(context)

    # Generate vectors for each chunk
    vectors = []
    timestamp = str(time.time())

    for i, chunk in enumerate(chunks):
        vector = get_vector_embeddings(chunk)
        vectors.append(
            {
                "id": f"{timestamp}_{i}",
                "values": vector,
                "metadata": {
                    "text": chunk,
                    "chunk_index": i,
                },
            }
        )

    return vectors
