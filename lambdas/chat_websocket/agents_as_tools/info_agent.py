import asyncio
from agents_as_tools.utils import get_shared_state_context
from globals.utils import ResourceUsageTracker, get_resource_usage_tracker_list
from langchain_core.messages.system import SystemMessage
from tools.web_search.bundled_tools import TOOLS as WEB_TOOLS
from llm_config import get_llm
from tools.web_search.serp.bundled_tools import TOOLS as SERP_TOOLS
from tools.apify.bundled_tools import TOOLS as APIFY_TOOLS
from tools.gsuite.bundled_tools import TOOLS as GSUITE_TOOLS
from tools.archival_memory.bundled_tools import TOOLS as ARCHIVAL_MEMORY_TOOLS
from tools.document_memory.bundled_tools import TOOLS as DOCUMENT_MEMORY_TOOLS
from tools.miro.bundled_tools import TOOLS as MIRO_TOOLS
from langgraph.prebuilt import create_react_agent
from tools.notion.bundled_tools import TOOLS as NOTION_TOOLS
from tools.spotify.bundled_tools import TOOLS as SPOTIFY_TOOLS
from data_classes.stateful_tool import BaseStatefulTool

from agents.prompts.descriptions.info_agent import PROMPT as AGENT_DESCRIPTION
from agents.prompts.instructions.info_agent import PROMPT as AGENT_INSTRUCTIONS

from data_classes.agent_as_tool import AgentAsTool
from pydantic import BaseModel, Field
from typing import ClassVar, Optional

from tools.web_search.serp.google_search import google_search

AGENT_NAME = "InfoAgent"

TOOLS = (
    WEB_TOOLS
    + SERP_TOOLS
    + APIFY_TOOLS
    + GSUITE_TOOLS
    + MIRO_TOOLS
    + NOTION_TOOLS
    + SPOTIFY_TOOLS
    + ARCHIVAL_MEMORY_TOOLS
    + DOCUMENT_MEMORY_TOOLS
)


class InfoAgentSchema(BaseModel):
    input_text: str = Field(
        ...,
        description="The input text to process. This can be a question, search query, or any text that needs information gathering.",
        examples=[
            "What is the current weather in New York?",
            "Find information about recent developments in AI",
            "Research the history of space exploration",
        ],
    )


class InfoAgentAsTool(BaseStatefulTool):
    name: ClassVar[str] = AGENT_NAME
    args_schema: Optional[type] = Field(default=InfoAgentSchema)

    def __init__(self, shared_state):
        super().__init__(
            name=AGENT_NAME, description=AGENT_DESCRIPTION, shared_state=shared_state
        )

    async def _arun(self, input_text: str):
        info_agent_resource_usage_tracker = await ResourceUsageTracker.create(
            usage_name="Info Agent",
            usage_description="Resource usage related to info agent for the task: "
            + input_text,
        )
        llm = get_llm(resource_usage_tracker_id=info_agent_resource_usage_tracker.id)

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
        print("Executing info agent with the input: ", input_text)
        print("-----------------------------------\n\n")

        return await create_react_agent(llm, TOOLS).ainvoke(
            {
                "messages": [
                    SystemMessage(content=system_prompt),
                    ("user", input_text),
                ]
            },
            config={"resource_usage_tracker_id": info_agent_resource_usage_tracker.id},
        )


if __name__ == "__main__":
    info_agent = InfoAgentAsTool(
        shared_state={
            "task_instructions": {},
            "detail_intent_instructions": {},
        }
    )
    asyncio.run(
        info_agent.arun("perform a google search on tomatoes and oranges parallelly ")
    )

    async def print_resource_usage():
        items = await get_resource_usage_tracker_list()
        for resource_id, resource_usage in items.items():
            print(f"Resource ID: {resource_id}")
            print(f"Resource Name: {resource_usage.usage_name}")
            print(f"Input Tokens: {resource_usage.input_tokens}")
            print(f"Output Tokens: {resource_usage.output_tokens}")
            print(f"Agent Instruction: {resource_usage.usage_description}")
            print("---")

    asyncio.run(print_resource_usage())