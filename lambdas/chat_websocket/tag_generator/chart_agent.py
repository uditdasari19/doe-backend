from langchain_openai import ChatOpenAI
from tag_generator.prompts.chart_agent import chart_agent_prompt

llm = ChatOpenAI(model="gpt-4o")

def apply_chart_tags(message):
    prompt = chart_agent_prompt + message
    response = llm.invoke([{"role": "user", "content": prompt}])
    print(f"Response after chart tags: {response.content}")
    return response.content