from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.tools import Tool
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import SystemMessage

AGENT_RULES_PROMPT = """\nFollow the rules below strictly:
        1) Work autonomously according to your specialty and help solving the query.
        2) Use tools and treat them as the source of truth.
        3) Do not ask for any clarification.
        4) Return the complete detailed response.
        5) Solve the complete task given to you accurately. Do not assume anything."""


def create_agent(llm, tools: list, system_prompt: str, instructions: str) -> str:
    """Create a tool-calling agent"""

    instructions += AGENT_RULES_PROMPT
    system_prompt += "\n" + instructions
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                system_prompt,
            ),
            MessagesPlaceholder(variable_name="messages"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )

    agent = create_tool_calling_agent(llm, tools, prompt)
    executor = AgentExecutor(agent=agent, tools=tools, handle_parsing_errors=True)
    return executor


def create_agent_as_tool(llm, tools: list, instructions: str, shared_state) -> str:
    """Create a tool-calling agent"""

    shared_state_context = ""
    for key, value in shared_state.items():
        shared_state_context += "The value of " + key + " is " + str(value) + "\n"

    shared_state_context = shared_state_context.replace("{", "<")
    shared_state_context = shared_state_context.replace("}", ">")

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                instructions,
            ),
            (
                "human",
                "Here is the currnt state in case you need it for tool calling: "
                + shared_state_context,
            ),
            MessagesPlaceholder(variable_name="messages"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )

    agent = create_tool_calling_agent(llm, tools, prompt)
    executor = AgentExecutor(
        agent=agent,
        tools=tools,
        handle_parsing_errors=True,
        max_execution_time=1000,
        max_iterations=500,
    )
    return executor
