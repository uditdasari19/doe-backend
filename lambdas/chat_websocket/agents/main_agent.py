from globals.utils import ResourceUsageTracker, get_resource_usage_tracker_list
from llm_config import get_llm

from agents_as_tools.info_agent import InfoAgentAsTool
from agents_as_tools.memory_agent import MemoryAgentAsTool
from agents_as_tools.smart_agent import SmartAgentAsTool
from agents_as_tools.creative_agent import CreativeAgentAsTool

from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate

from agents.prompts.instructions.main_agent import PROMPT as AGENT_INSTRUCTIONS

AGENT_NAME = "MainAgent"


async def create_main_agent(shared_state):
    TOOLS = (
        InfoAgentAsTool(shared_state=shared_state),
        MemoryAgentAsTool(shared_state=shared_state),
        SmartAgentAsTool(shared_state=shared_state),
        CreativeAgentAsTool(shared_state=shared_state),
    )

    resource_usage_tracker = await ResourceUsageTracker.create(
        usage_name="Main Agent",
        usage_description="Resource usage related to main agent",
    )

    dynamic_task_instructions = shared_state["task_instructions"].get(AGENT_NAME, "")
    dynamic_intent_instructions = shared_state["detail_intent_instructions"].get(
        AGENT_NAME, ""
    )
    llm = get_llm(resource_usage_tracker_id=resource_usage_tracker.id)
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                AGENT_INSTRUCTIONS
                + dynamic_task_instructions
                + dynamic_intent_instructions,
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


if __name__ == "__main__":
    shared_state = {
        "task_instructions": {"MainAgent": "You are a helpful assistant."},
        "detail_intent_instructions": {"MainAgent": "You are a helpful assistant."},
        "existing_messages": [],
    }
    main_agent_executor = create_main_agent(shared_state)
    print(main_agent_executor.invoke({"input": "What is capital of India"}))
    resource_usage_tracker_list = get_resource_usage_tracker_list()
    for key, value in resource_usage_tracker_list.items():
        print(f"{key}: {value}")
