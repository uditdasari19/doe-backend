import requests
import json
import os
import openai
from langchain_core.messages import AIMessage

from globals.utils import add_input_token_usage, add_output_token_usage


class GPT4oPreviewReasoning:
    """
    Wraps the GPT-o1-preview reasoning model mimicking the Langchain interface
    """

    def __init__(self, resource_usage_tracker_id: str):
        self.resource_usage_tracker_id = resource_usage_tracker_id

    async def ainvoke(self, prompt: str):
        content = await query_o1_preview(prompt, self.resource_usage_tracker_id)
        return AIMessage(content=content)


# Don't use COT - https://platform.openai.com/docs/guides/reasoning/advice-on-prompting
async def query_o1_preview(prompt: str, resource_usage_tracker_id: str) -> str:
    """
    Sends a query to the OpenAI o1 Preview model using the OpenAI API key and returns the response.

    Args:
        prompt (str): The input query to send to the LLM.
        conversation_id (str): The ID of the conversation.

    Returns:
        str: The response from the LLM.

    Raises:
        Exception: If there's an error in the API call or response.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY environment variable is not set")

    # Set the OpenAI API key
    openai.api_key = api_key
    max_retries = 4
    retry_count = 0
    while retry_count < max_retries:
        try:
            print("o1-preview is thinking...")

            messages = [{"role": "user", "content": prompt}]

            result = openai.chat.completions.create(
                model="o1-preview", messages=messages
            )

            # Parse and return the response content
            if hasattr(result, "usage"):
                input_tokens = result.usage.prompt_tokens
                output_tokens = result.usage.completion_tokens
                print(f"Input tokens: {input_tokens}, Output tokens: {output_tokens}")
                await add_input_token_usage(resource_usage_tracker_id, input_tokens)
                await add_output_token_usage(resource_usage_tracker_id, output_tokens)

            return result.choices[0].message.content.strip()
        except openai.RateLimitError:
            retry_count += 1
            if retry_count < max_retries:
                print(
                    f"Rate limit hit, retrying... (Attempt {retry_count + 1}/{max_retries})"
                )
                import time

                time.sleep(2**retry_count)  # Exponential backoff
                continue
            raise Exception("Rate limit exceeded after multiple retries.")
        except Exception as e:
            raise Exception(f"Error querying o1-preview: {str(e)}")


# Example usage
if __name__ == "__main__":
    response = query_o1_preview("What is the capital of France?", "123")
    print(response)
