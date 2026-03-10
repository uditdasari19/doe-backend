from globals.utils import ResourceUsageTracker
from llm_config import get_llm, ModelName
from tools.doe_lite.tools.memory_retrieval import memory_retrieval
from tools.doe_lite.tools.web_search import web_search

from agents.prompts.instructions.doe_lite_agent import PROMPT as AGENT_INSTRUCTIONS

from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate

AGENT_NAME = "DoeLite"

TOOLS = (memory_retrieval, web_search)


async def create_doe_lite_agent(shared_state):
    resource_usage_tracker = await ResourceUsageTracker.create(
        usage_name="DoeLite",
        usage_description="Resource usage related to DoeLite",
    )
    llm = get_llm(
        model=ModelName.GPT_4O_MINI, resource_usage_tracker_id=resource_usage_tracker.id
    )
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                AGENT_INSTRUCTIONS + "\n" + "user_id: " + shared_state["user_id"],
            ),
        ]
        + shared_state["existing_messages"]
        + [
            ("human", "{input}"),
            ("placeholder", "{agent_scratchpad}"),
        ],
    )

    agent = create_tool_calling_agent(llm, TOOLS, prompt)
    agent_executor = AgentExecutor(agent=agent, tools=TOOLS, handle_parsing_errors=True)
    return agent_executor
