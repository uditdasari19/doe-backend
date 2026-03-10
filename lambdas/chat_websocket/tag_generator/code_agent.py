from langchain_openai import ChatOpenAI
from tag_generator.prompts.code_agent import code_agent_prompt

llm = ChatOpenAI(model="gpt-4o")

def apply_code_tags(message):
    prompt = code_agent_prompt + message
    response = llm.invoke([{"role": "user", "content": prompt}])
    print(f"Response after code tags: {response.content}")
    return response.content