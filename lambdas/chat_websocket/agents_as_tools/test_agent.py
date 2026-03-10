import asyncio
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

# from agents_as_tools.info_agent import TOOLS
from dynamic_tool_wrapper.dynamic_tool_wrapper import DynamicToolWrapper
from globals.utils import ResourceUsageTracker, get_resource_usage_tracker
from langchain_core.messages.system import SystemMessage
from llm_config import ModelName, get_llm
from tools.web_search.serp.google_search import google_search


@tool
async def get_some_sauce(sauce_color: str, config: RunnableConfig):
    """
    This is a test tool
    """
    print("\n=== Inside get_some_sauce ===")
    print("Received sauce_color:", sauce_color)
    # print("Received config:", config)
    return "sauce id: 123"


async def main():

    token_usage = await ResourceUsageTracker.create(
        usage_name="Agent: " + "test_agent",
        usage_description="Agent description: " + "test_agent",
    )
    config = {
        "configurable": {
            "user_id": 123,
            "conversation_id": 1234,
            "resource_usage_tracker_id": token_usage.id,
        }
    }
    models = [
        # ModelName.CLAUDE_LATEST,
        # ModelName.CLAUDE_3_SONNET,
        # ModelName.GEMINI_PRO_1_5,
        # ModelName.OPENAI_MINI_LATEST,
        # ModelName.GPT_4O_MINI,
        ModelName.GPT_4O_EXTENDED,
        # ModelName.GPT_O1_MINI_REASONING,
        # ModelName.GPT_O1_PREVIEW_REASONING,
    ]

    for model in models:
        llm = get_llm(model=model, resource_usage_tracker_id=token_usage.id)
        print("invoking model: ", model)
        await llm.ainvoke("Hello!")
    resource_usage_tracker = await get_resource_usage_tracker(token_usage.id)
    print("resource_usage_tracker: ", resource_usage_tracker)
    # agent = create_react_agent(llm, [get_some_sauce])
    # response = await agent.ainvoke(
    #     {
    #         "messages": [
    #             SystemMessage(content="""You are a helpful AI assistant."""),
    #             (
    #                 "user",
    #                 "get me red and green sauce",
    #             ),
    #         ]
    #     },
    #     config=config,
    # )
    # print("response: ", response)


if __name__ == "__main__":
    asyncio.run(main())
