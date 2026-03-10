import requests
import os
import asyncio
from pinecone import Pinecone
from langchain_core.tools import tool
from get_vector_embeddings import get_vector_embeddings
from pinecone.exceptions import PineconeApiAttributeError
from chat_memory.retrieval import retrieve_relevant_facts, retrieve_relevant_summary
from langchain_core.runnables import RunnableConfig

pc = Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))
archival_index = pc.Index("archival-memory")


async def get_result_from_archival_memory(user_id, query):
    vector = get_vector_embeddings(query)
    try:
        results = archival_index.query(
            vector=vector, top_k=3, namespace=user_id, include_metadata=True
        )
    except PineconeApiAttributeError as e:
        print(f"Pinecone API attribute error: {e}")
        return "no archival memory"
    except Exception as e:
        print(f"Unexpected issue: {e}")
        return "no archival memory"

    if len(results.get("matches", [])) == 0:
        return "no archival memory"

    response = "Here are the context chunks from archival memory: \n"
    for result in results["matches"]:
        if result["score"] > 0.6:
            text = result["metadata"]["text"]
            print("Text retrieved from archival memory: ", text)
            response = response + "Chunk: " + text + "\n"
    return response


@tool
async def memory_retrieval(
    user_id: str,
    query: str,
    motivation: str,
    config: RunnableConfig = None,
):
    """
    Tool to be used to retrieve user memories, documents, texts etc.
    This needs to be used to answer queries regarding the user.

    Parameters:
        user_id (str): The id of the user whose past context should be fetched.
        query (str): Query which will be used to retrieve similar memories.
        motivation (str): Motivation behind the retrieval.
    """
    print("I am here in the memory retrieval")
    facts_task = asyncio.to_thread(retrieve_relevant_facts, user_id, query)
    summaries_task = asyncio.to_thread(retrieve_relevant_summary, user_id, query)
    archival_memory_task = await get_result_from_archival_memory(
        user_id=user_id, query=query
    )

    facts, summaries, archival_memory = await asyncio.gather(
        facts_task, summaries_task, archival_memory_task
    )

    return str(
        {"facts": facts, "summaries": summaries, "archival_memory": archival_memory}
    )
