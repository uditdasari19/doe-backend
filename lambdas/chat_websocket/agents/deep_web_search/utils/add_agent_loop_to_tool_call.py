def add_agent_loop_to_tool_call(response, state):
    # If response has tool calls, add agent_loop_id to each tool call's args
    if hasattr(response, "tool_calls") and response.tool_calls:
        for tool_call in response.tool_calls:
            if tool_call.get("type") == "tool_call":
                # Add agent_loop_id to the tool arguments if not already present
                if "args" not in tool_call:
                    tool_call["args"] = {}
                tool_call["args"]["agent_loop_id"] = state.get("agent_loop_id")

    return response
