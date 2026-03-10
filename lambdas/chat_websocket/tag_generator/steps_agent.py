from langchain_openai import ChatOpenAI
from tag_generator.prompts.steps_agent import steps_agent_prompt

llm = ChatOpenAI(model="gpt-4o")

def apply_steps_tags(message):
    prompt = steps_agent_prompt + message
    response = llm.invoke([{"role": "user", "content": prompt}])
    print(f"Response after steps tags: {response.content}")
    return response.content