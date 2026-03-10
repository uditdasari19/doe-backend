from langgraph.graph import END

from agents.deep_web_search.classes.agent_state import AgentState


def should_continue(state: AgentState):
    messages = state["messages"]
    # print("messages: ", messages)
    last_message = messages[-1]
    print("last_message: ", last_message)
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"
    return END
