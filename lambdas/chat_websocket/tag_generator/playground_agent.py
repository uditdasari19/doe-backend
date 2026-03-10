from langchain_openai import ChatOpenAI
from tag_generator.prompts.playground_agent import playground_agent_prompt

llm = ChatOpenAI(model="gpt-4o")

def apply_playground_tags(message):
    prompt = playground_agent_prompt + message
    response = llm.invoke([{"role": "user", "content": prompt}])
    print(f"Response after playground tags: {response.content}")
    return response.content