import requests
import json
import os
# Don't use COT - https://platform.openai.com/docs/guides/reasoning/advice-on-prompting
def query_40_extended(query: str) -> str:
    """
    Sends a query to the OpenRouter O1 Mini LLM and returns the response.
    Args:
        query (str): The input query to send to the LLM.
    Returns:
        str: The response from the LLM.
    Raises:
        Exception: If there's an error in the API call or response.
    """
    # print(f"Querying O1 Mini with query: {query}")
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY environment variable is not set")
    headers = {
        "Authorization": f"Bearer {api_key}",
    }
    data = {
        "model": "gpt-4o-extended",
        "messages": [{"role": "user", "content": query}],
    }
    try:
        print("O1 mini is thinking...")
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            data=json.dumps(data),
        )
        print(f"O1 mini response: {response.json()}")
        response.raise_for_status()
        result = response.json()
        return result["choices"][0]["message"]["content"].strip()
    except requests.RequestException as e:
        raise Exception(f"Error querying O1 Mini: {str(e)}")