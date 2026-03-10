from langchain_openai import ChatOpenAI
from tag_generator.prompts.app_agent import app_agent_prompt

llm = ChatOpenAI(model="gpt-4o")

def apply_app_tags(message):
    prompt = app_agent_prompt + message
    response = llm.invoke([{"role": "user", "content": prompt}])
    print(f"Response after app tags: {response.content}")
    return response.content