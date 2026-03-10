from pydantic import BaseModel, Field
from globals.utils import ResourceUsageTracker
from llm_config import get_llm
from data_classes.agent_as_tool import AgentAsTool
from data_classes.stateful_tool import BaseStatefulTool
from tools.dimensional_capabilities.bundled_tools import (
    TOOLS as DIMENSIONAL_CAPABILITIES_TOOLS,
)
from agents.prompts.descriptions.creative_agent import PROMPT as AGENT_DESCRIPTION
from agents.prompts.instructions.creative_agent import PROMPT as AGENT_INSTRUCTIONS
import re
from typing import ClassVar, Optional

AGENT_NAME = "CreativeAgent"

# Using dimensional capabilities tools for creative tasks
TOOLS = DIMENSIONAL_CAPABILITIES_TOOLS


class CreativeAgentSchema(BaseModel):
    input_text: str = Field(
        ...,
        description="The input text to process. This can be a creative task, brainstorming session, or any task requiring imaginative thinking and dimensional capabilities.",
        examples=[
            "Generate a 3d point cloud of a man in a red shirt",
            "Brainstorm innovative solutions for reducing plastic waste",
            "Create a unique story concept combining sci-fi and fantasy elements",
            "Design an unconventional approach to urban transportation",
        ],
    )


class CreativeAgentAsTool(BaseStatefulTool):
    name: ClassVar[str] = AGENT_NAME
    args_schema: Optional[type] = Field(default=CreativeAgentSchema)

    def __init__(self, shared_state):
        super().__init__(
            name=AGENT_NAME, description=AGENT_DESCRIPTION, shared_state=shared_state
        )

    async def _arun(self, input_text: str):
        creative_agent_resource_usage_tracker = await ResourceUsageTracker.create(
            usage_name="Creative Agent",
            usage_description="Resource usage related to creative agent for the task: "
            + input_text,
        )
        llm = get_llm(
            resource_usage_tracker_id=creative_agent_resource_usage_tracker.id
        )
        dynamic_task_instructions = self.shared_state["task_instructions"].get(
            AGENT_NAME, ""
        )
        dynamic_intent_instructions = self.shared_state[
            "detail_intent_instructions"
        ].get(AGENT_NAME, "")
        creative_agent = AgentAsTool(
            llm,
            AGENT_NAME,
            AGENT_DESCRIPTION,
            AGENT_INSTRUCTIONS
            + dynamic_task_instructions
            + dynamic_intent_instructions,
            TOOLS,
            self.shared_state,
        )
        print("\n\n-----------------------------------")
        print("Executing creative agent with the input: ", input_text)
        print("-----------------------------------\n\n")
        raw_response = await creative_agent.agent_executor.ainvoke(
            {"messages": [input_text]}
        )
        extracted_urls = self.extract_urls(raw_response.get("output"))
        print("Extracted URLs: ", extracted_urls, "raw_response: ", raw_response)
        return {
            "input": input_text,
            "raw_response": raw_response,
            "urls": extracted_urls,
        }

    def extract_urls(self, output: list) -> list:
        """Extracts URLs for generated_blobs from the raw response."""
        urls = []
        for response_item in output:
            if isinstance(response_item, dict) and "text" in response_item:
                text_content = response_item["text"]
                print("Extracting URLs from text content: ", text_content)
                # Match URLs from llm-generated-blobs
                generated_blob_match = re.search(
                    r'https://llm-generated-blobs\.s3\.amazonaws\.com[^\s"\)]+',
                    text_content,
                )
                if generated_blob_match:
                    urls.append(generated_blob_match.group(0))
        return urls
