from pinecone import Pinecone
import os
import requests
import openai
import uuid
from pydantic import BaseModel
from globals.utils import ResourceUsageTracker
from llm_config import get_llm, ModelName
from s3_utils import upload_text_to_s3


pc = Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))
pc_index = pc.Index("short-term-memory")


def upload_to_cache(chat_id: str, tool_params: str, tool_result: str, tool_name: str):
    tool_params_embeddings = get_vector_embeddings(tool_params)
    tool_result_url = upload_text_to_s3(
        tool_result, "tool-result-cache", str(uuid.uuid4()) + ".txt"
    )
    item = {
        "id": f"{chat_id}{hash(tool_params)}",
        "values": tool_params_embeddings,
        "metadata": {
            "tool_params": tool_params,
            "tool_result_url": tool_result_url,
            "tool_name": tool_name,
        },
    }
    pc_index.upsert(vectors=[item], namespace=chat_id)


async def query_cache(
    chat_id: str, tool_params: str, tool_name: str, top_k=5, config=None
):
    tool_params_embeddings = get_vector_embeddings(tool_params)

    results_intermediate = pc_index.query(
        vector=tool_params_embeddings,
        top_k=top_k,
        namespace=chat_id,
        include_metadata=True,
    )

    results = [
        {
            "tool_params": match["metadata"]["tool_params"],
            "tool_result": get_tool_result(match["metadata"]),
            "tool_name": match["metadata"]["tool_name"],
        }
        for match in results_intermediate["matches"]
    ]

    for result in results:
        if "tool_name" in result and tool_name != result["tool_name"]:
            continue
        if await check_cache_result_reusablity(
            result["tool_params"], tool_params, config
        ):
            return result

    return None


async def check_cache_result_reusablity(
    original_tool_params, request_tool_params, config=None
):
    class IsCacheResultUsable(BaseModel):
        is_cache_result_usable: bool

    configurable = config.get("configurable", {})
    resource_usage_tracker_id = configurable.get("resource_usage_tracker_id", None)
    llm = get_llm(resource_usage_tracker_id=resource_usage_tracker_id)

    prompt = f"""You are an expert at determining if cached tool results can be reused based on tool parameters.

    Original tool parameters that produced the cached result:
    {original_tool_params}

    New tool parameters for the current request:
    {request_tool_params}

    Analyze if the cached result from the original parameters can be reused for the new parameters.
    Consider:
    1. Are the core parameters/inputs semantically equivalent even if worded differently?
    2. Would the tool produce materially different results with the new parameters?
    3. Are there any time-sensitive or context-dependent parameters that would make reuse invalid?

    Return true ONLY if you are highly confident the cached result would be valid and appropriate to reuse.
    Return false if there is any meaningful difference that could affect the result.
    """

    response = await llm.with_structured_output(IsCacheResultUsable).ainvoke(prompt)

    return response


def get_vector_embeddings(string: str):
    response = openai.embeddings.create(model="text-embedding-3-large", input=string)
    return response.data[0].embedding


def prepare_tool_params_for_cache(arg_dict, description):
    return str(description) + "\n\n" + str(arg_dict)


def get_tool_result(match_metadata):
    if "tool_result_url" not in match_metadata:
        return match_metadata["tool_result"]
    else:
        tool_result_url = match_metadata["tool_result_url"]
        tool_result = requests.get(tool_result_url)
        return tool_result.text
