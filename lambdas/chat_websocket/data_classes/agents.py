from agents.utils import create_agent


class Agent:
    def __init__(self, llm, name, description, instructions, tools):
        self.llm = llm
        self.name = name
        self.description = description
        self.instructions = instructions
        self.tools = tools
        self.agent_executor = create_agent(llm, tools, description, instructions)
