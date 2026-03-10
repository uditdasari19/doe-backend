import asyncio
import re
from agents_as_tools.utils import get_shared_state_context
from globals.utils import ResourceUsageTracker
from langchain_core.messages.system import SystemMessage
from llm_config import get_llm
from langgraph.prebuilt import create_react_agent
from pydantic import BaseModel, Field
from data_classes.stateful_tool import BaseStatefulTool
from typing import ClassVar, Optional

from tools.code_assistant.bundled_tools import TOOLS as CODE_ASSISTANT_TOOLS
from tools.reasoning.bundled_tools import TOOLS as REASONING_TOOLS
from tools.web_search.simple_web_search import simple_web_search
from tools.testing.website_testing_tool import TOOLS as WEBSITE_TESTING

from agents.prompts.descriptions.smart_agent import PROMPT as AGENT_DESCRIPTION
from agents.prompts.instructions.smart_agent import PROMPT as AGENT_INSTRUCTIONS

AGENT_NAME = "SmartAgent"

TOOLS = CODE_ASSISTANT_TOOLS + REASONING_TOOLS + [simple_web_search] + WEBSITE_TESTING


class SmartAgentSchema(BaseModel):
    input_text: str = Field(
        ...,
        description="The input text to process. This can be a coding question, a problem that needs logical reasoning, or a complex task that requires multiple steps.",
        examples=[
            "Help me write a Python function to sort a list of dictionaries by a specific key",
            "Debug why this React component isn't rendering properly",
            "Analyze this algorithm and suggest optimizations",
            "Help me understand how to implement a binary search tree",
        ],
    )


class SmartAgentAsTool(BaseStatefulTool):
    name: ClassVar[str] = AGENT_NAME
    args_schema: Optional[type] = Field(default=SmartAgentSchema)

    def __init__(self, shared_state):
        super().__init__(
            name=AGENT_NAME, description=AGENT_DESCRIPTION, shared_state=shared_state
        )

    async def _arun(self, input_text: str):
        smart_agent_resource_usage_tracker = await ResourceUsageTracker.create(
            usage_name="Smart Agent",
            usage_description="Resource usage related to smart agent for the task: "
            + input_text,
        )
        llm = get_llm(resource_usage_tracker_id=smart_agent_resource_usage_tracker.id)

        dynamic_task_instructions = self.shared_state["task_instructions"].get(
            AGENT_NAME, ""
        )
        dynamic_intent_instructions = self.shared_state[
            "detail_intent_instructions"
        ].get(AGENT_NAME, "")

        system_prompt = (
            "Agent Instructions: "
            + AGENT_INSTRUCTIONS
            + "\n"
            + "Dynamic Task Instructions: "
            + dynamic_task_instructions
            + "\n"
            + "Dynamic Intent Instructions: "
            + dynamic_intent_instructions
            + "\n"
            + "Here is the current state in case you need it for tool calling: "
            + get_shared_state_context(self.shared_state)
        )

        print("\n\n-----------------------------------")
        print("Executing smart agent with the input: ", input_text)
        print("-----------------------------------\n\n")
        raw_response = await create_react_agent(llm, TOOLS).ainvoke(
            {
                "messages": [
                    SystemMessage(content=system_prompt),
                    ("user", input_text),
                ]
            },
            config={"resource_usage_tracker_id": smart_agent_resource_usage_tracker.id},
        )
        extracted_urls = self.extract_urls(raw_response.get("output"))
        print("Raw response: ", raw_response)
        print("Extracted URLs: ", extracted_urls)
        structured_output = {
            "input": input_text,
            "raw_response": raw_response,
            "urls": extracted_urls,
        }
        return structured_output

    def extract_urls(self, output: list) -> list:
        """Extracts URLs for generated_code_url and visualizations from the raw response."""
        urls = []
        for response_item in output:
            if isinstance(response_item, dict) and "text" in response_item:
                text_content = response_item["text"]
                # More flexible pattern that matches the URL regardless of preceding text
                generated_code_url_match = re.search(
                    r'https://llm-generated-code\.s3\.amazonaws\.com[^\s"\)]+',
                    text_content,
                )
                if generated_code_url_match:
                    urls.append(generated_code_url_match.group(0))

                # Look for visualizations with the visualizations-from-codegen.s3.amazonaws.com pattern
                visualizations_match = re.search(
                    r'https://visualizations-from-codegen\.s3\.amazonaws\.com[^\s"]+',
                    text_content,
                )
                if visualizations_match:
                    urls.append(visualizations_match.group(0))
        return urls
