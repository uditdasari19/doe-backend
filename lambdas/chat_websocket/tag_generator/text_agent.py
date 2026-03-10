from langchain_openai import ChatOpenAI
from tag_generator.prompts.text_agent import text_agent_prompt

llm = ChatOpenAI(model="gpt-4o")

def apply_text_tags(message):
    prompt = text_agent_prompt + message
    response = llm.invoke([{"role": "user", "content": prompt}])
    print(f"Response after text tags: {response.content}")
    return response.content