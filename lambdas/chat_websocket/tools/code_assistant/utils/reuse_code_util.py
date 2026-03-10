from pinecone import Pinecone
from enum import Enum
import openai
import os
from llm_config import get_llm, ModelName
from pydantic import BaseModel
import json

# Initialize Pinecone client
pc = Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))
pc_index = pc.Index("generated-code")


class SupportedLanguage(Enum):
    """Enum representing supported programming languages"""

    PYTHON = "python"
    JAVA = "java"
    C = "c"
    COQ = "coq"
    LEAN = "lean"
    MATHEMATICA = "mathematica"


def upload_to_pinecone(supported_language: SupportedLanguage, question, solution_dict):
    """
    Uploads a question and a solution dictionary to Pinecone.

    Args:
        supported_language (SupportedLanguage): The supported language enum.
        question (str): The question to upload.
        solution_dict (dict): The solution dictionary to upload.
    """
    question_embedding = get_vector_embeddings(question)
    item = {
        "id": f"{supported_language.value}-{hash(question)}",
        "values": question_embedding,
        "metadata": {
            "question": question,
            "solution_dict": json.dumps(
                solution_dict
            ),  # Convert dict to JSON string for storage and easy parsing later
        },
    }
    pc_index.upsert(vectors=[item], namespace=supported_language.value)


def query_pinecone(supported_language, query_text, top_k=5):
    """
    Queries Pinecone using the given question and retrieves relevant questions and solution_dict.

    Args:
        supported_language (SupportedLanguage): The supported language enum.
        query (str): The query string.
        top_k (int): Number of top results to return.

    Returns:
        list[dict]: List of results containing questions and their solution_dict.
    """
    query_embedding = get_vector_embeddings(query_text)

    results = pc_index.query(
        vector=query_embedding,
        top_k=top_k,
        namespace=supported_language.value,
        include_metadata=True,
    )

    return [
        {
            "question": match["metadata"]["question"],
            "solution_dict": json.loads(match["metadata"]["solution_dict"]),
        }
        for match in results["matches"]
    ]


def check_code_reusability(original_code_request, existing_code_request):
    """
    Check if code for an existing request can be reused for a new request.

    Args:
        original_code_request (str): The new code request to check
        existing_code_request (str): The existing code request to compare against

    Returns:
        bool: True if existing code can be reused, False otherwise
    """

    class IsCodeReusable(BaseModel):
        """Returns if the code can be reused."""

        is_code_reusable: bool

    llm = get_llm()

    prompt = f"""Compare these two code requests and determine if code written for the existing request could be reused or adapted for the original request:

        Original request: {original_code_request}

        Existing request: {existing_code_request}

        Important considerations:
        - Are the core requirements similar?
        - Would the solution approach be the same?

        Please analyze carefully and return True only if the existing code could reasonably be reused.
        Return False if the requests are too different or would require a completely new solution.
        """

    response = llm.with_structured_output(IsCodeReusable).invoke(prompt)
    return response


def get_vector_embeddings(string: str):
    response = openai.embeddings.create(model="text-embedding-3-large", input=string)
    return response.data[0].embedding
