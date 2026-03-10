import requests
import json
import os
import re
import logging
import time
from langchain_core.messages import AIMessage

from globals.utils import add_input_token_usage, add_log_probability, add_output_token_usage

logger = logging.getLogger(__name__)


def extract_code_from_prompt(text):
    pattern = r"```(?:[\w-]+)?\n(.*?)```"
    match = re.search(pattern, text, re.DOTALL)
    return match.group(1).strip() if match else text


def round_trip_optimization(
    system_prompt: str,
    initial_query: str,
    original_code: str,
    model="openai/gpt-4o:extended",
) -> str:
    api_key = os.getenv("OPENROUTER_API_KEY")

    if not api_key:
        raise ValueError("OPENROUTER_API_KEY environment variable is not set")

    headers = {
        "Authorization": f"Bearer {api_key}",
    }

    def call_openrouter(messages):
        data = {
            "model": model,
            "messages": messages,
            "logprobs": True,
        }
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            data=json.dumps(data),
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"].strip()

    try:
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": initial_query},
        ]
        c1 = call_openrouter(messages)

        messages.append({"role": "assistant", "content": c1})
        messages.append(
            {
                "role": "user",
                "content": "Summarize or describe the code you just created. The summary should be in form of an instruction such that, given the instruction you can create the code yourself.",
            }
        )
        q2 = call_openrouter(messages)

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": q2},
        ]
        c2 = call_openrouter(messages)

        c1 = extract_code_from_prompt(c1)
        print("***************** First Code *************")
        print(c1)
        c2 = extract_code_from_prompt(c2)
        print("***************** Second Code *************")
        print(c2)
        if c1.strip() == c2.strip():
            print("We have a match")
            return c1

        messages = [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": f"Initial query: {initial_query}\n\nFirst generated code (C1):\n{c1}\n\nSecond generated code (C2):\n{c2}\n\nBased on the initial query and these two different code implementations, generate a final, optimized version of the code. Only respond with the final code, do not return anything else.",
            },
        ]
        c3 = call_openrouter(messages)
        c3 = extract_code_from_prompt(c3)
        print("***************** Third Code *************")
        print(c3)
        return c3

    except Exception as e:
        print(f"An error occurred: {e}")
        return original_code


class GPT4oExtended:
    def __init__(self, resource_usage_tracker_id: str):
        self.resource_usage_tracker_id = resource_usage_tracker_id

    async def ainvoke(self, prompt: str):
        content = await query_4o_extended(
            prompt,
            system_prompt="You are a helpful coding assistant.",
            resource_usage_tracker_id=self.resource_usage_tracker_id,
        )
        return AIMessage(content=content)


async def query_4o_extended(
    query: str,
    system_prompt: str = "You are a helpful coding assistant.",
    resource_usage_tracker_id: str = None,
) -> str:
    def extract_code_from_text(text):
        pattern = r"```(?:[\w-]+)?\n(.*?)```"
        return bool(re.search(pattern, text, re.DOTALL))

    def calculate_total_logprob(logprobs_data):
        return sum(item.get("logprob", 0) for item in logprobs_data.get("content", []))

    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY environment variable is not set")

    headers = {
        "Authorization": f"Bearer {api_key}",
    }

    data = {
        "model": "openai/gpt-4o:extended",
        "messages": [{"role": "user", "content": query}],
        "logprobs": True,
    }

    max_retries = 4
    retry_count = 0
    while retry_count < max_retries:
        try:
            print("4o extended is thinking...")
            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                data=json.dumps(data),
            )
            response.raise_for_status()
            result = response.json()
            print("gpt 4o extended result: ", result)

            # Calculate and store total logprob
            if "choices" in result and result["choices"]:
                logprobs = result["choices"][0].get("logprobs", {})
                total_logprob = calculate_total_logprob(logprobs)
                print(f"Total logprob score: {total_logprob}")
                await add_log_probability(resource_usage_tracker_id, total_logprob)

            # Extract token usage
            if "usage" in result:
                input_tokens = result["usage"]["prompt_tokens"]
                output_tokens = result["usage"]["completion_tokens"]
                await add_input_token_usage(resource_usage_tracker_id, input_tokens)
                await add_output_token_usage(resource_usage_tracker_id, output_tokens)
            content = result["choices"][0]["message"]["content"].strip()

            if extract_code_from_text(content):
                print(
                    "Code detected in the response. Triggering round-trip optimization..."
                )
                return round_trip_optimization(system_prompt, query, content)

            return content
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 429:
                retry_count += 1
                if retry_count < max_retries:
                    print(
                        f"Rate limit hit, retrying... (Attempt {retry_count + 1}/{max_retries})"
                    )
                    time.sleep(2**retry_count)
                    continue
            raise Exception(f"Error querying 4o extended: {str(e)}")
        except requests.RequestException as e:
            raise Exception(f"Error querying 4o extended: {str(e)}")


if __name__ == "__main__":
    print(query_4o_extended("Write a function that returns the sum of two numbers."))
