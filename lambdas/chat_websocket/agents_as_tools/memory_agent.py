import asyncio
from agents_as_tools.utils import get_shared_state_context
from globals.utils import ResourceUsageTracker
from langchain_core.messages.system import SystemMessage
from llm_config import get_llm
from langgraph.prebuilt import create_react_agent
from pydantic import BaseModel, Field
from data_classes.stateful_tool import BaseStatefulTool
from typing import ClassVar, Optional

from tools.long_term_memory.bundled_tools import TOOLS as LONG_TERM_MEMORY_TOOLS
from tools.document_memory.bundled_tools import TOOLS as DOCUMENT_MEMORY_TOOLS
from tools.archival_memory.bundled_tools import TOOLS as ARCHIVAL_MEMORY_TOOLS

from agents.prompts.descriptions.memory_agent import PROMPT as AGENT_DESCRIPTION
from agents.prompts.instructions.memory_agent import PROMPT as AGENT_INSTRUCTIONS

AGENT_NAME = "MemoryAgent"

TOOLS = LONG_TERM_MEMORY_TOOLS + DOCUMENT_MEMORY_TOOLS + ARCHIVAL_MEMORY_TOOLS


class MemoryAgentSchema(BaseModel):
    input_text: str = Field(
        ...,
        description="The input text to process. This can be a question about past conversations, a request to store information, or a query about previously stored knowledge.",
        examples=[
            "What did we discuss about project timelines last week?",
            "Remember that the meeting is scheduled for next Tuesday at 2 PM",
            "What information do we have about the marketing strategy?",
        ],
    )


class MemoryAgentAsTool(BaseStatefulTool):
    name: ClassVar[str] = AGENT_NAME
    args_schema: Optional[type] = Field(default=MemoryAgentSchema)

    def __init__(self, shared_state):
        super().__init__(
            name=AGENT_NAME, description=AGENT_DESCRIPTION, shared_state=shared_state
        )

    async def _arun(self, input_text: str):
        memory_agent_resource_usage_tracker = await ResourceUsageTracker.create(
            usage_name="Memory Agent",
            usage_description="Resource usage related to memory agent for the task: "
            + input_text,
        )
        llm = get_llm(resource_usage_tracker_id=memory_agent_resource_usage_tracker.id)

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
        print("Executing memory agent with the input: ", input_text)
        print("-----------------------------------\n\n")

        return await create_react_agent(llm, TOOLS).ainvoke(
            {
                "messages": [
                    SystemMessage(content=system_prompt),
                    ("user", input_text),
                ]
            },
            config={
                "resource_usage_tracker_id": memory_agent_resource_usage_tracker.id
            },
        )
