import os
import requests
from dotenv import load_dotenv

load_dotenv()

from globals.utils import add_input_token_usage, add_output_token_usage
from langchain_core.messages.ai import AIMessage


class GeminiPro1_5:
    """
    Wraps the Gemini 1.5 Pro model mimicking the Langchain interface
    """

    def __init__(self, resource_usage_tracker_id: str):
        self.resource_usage_tracker_id = resource_usage_tracker_id

    async def ainvoke(self, prompt: str):
        content = await query_gemini_pro_1_5(prompt, self.resource_usage_tracker_id)
        return AIMessage(content=content)


async def query_gemini_pro_1_5(query: str, resource_usage_tracker_id: str) -> str:
    """
    Sends a query to the Gemini 1.5 Pro model via OpenRouter API and returns the response.

    Args:
        query (str): The input query to send to the LLM.

    Returns:
        str: The response from the LLM.

    Raises:
        Exception: If there's an error in the API call or response.
    """
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY environment variable is not set")
    if not resource_usage_tracker_id:
        raise ValueError("resource_usage_tracker_id is required for Gemini 1.5 Pro")

    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

    data = {
        "model": "google/gemini-2.0-pro-exp-02-05:free",
        "messages": [{"role": "user", "content": query}],
    }

    try:
        print("Gemini is thinking...")
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions", headers=headers, json=data
        )

        if response.status_code == 200:
            result = response.json()
            if "usage" in result:
                input_tokens = result["usage"]["prompt_tokens"]
                output_tokens = result["usage"]["completion_tokens"]
                await add_input_token_usage(resource_usage_tracker_id, input_tokens)
                await add_output_token_usage(resource_usage_tracker_id, output_tokens)
            return result["choices"][0]["message"]["content"]
        else:
            raise Exception(
                f"API request failed with status code {response.status_code}: {response.text}"
            )

    except requests.exceptions.RequestException as e:
        raise Exception(f"Error querying Gemini: {str(e)}")
    except Exception as e:
        raise Exception(f"Error processing Gemini response: {str(e)}")


if __name__ == "__main__":
    response = query_gemini_pro_1_5("What is the capital of France?", "123")
    print(response)
