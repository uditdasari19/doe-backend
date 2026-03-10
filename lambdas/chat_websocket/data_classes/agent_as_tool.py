from agents.utils import create_agent_as_tool


class AgentAsTool:
    def __init__(self, llm, name, description, instructions, tools, shared_state):
        self.llm = llm
        self.name = name
        self.description = description
        self.instructions = instructions
        self.tools = tools
        self.agent_executor = create_agent_as_tool(llm, tools, instructions, shared_state)
