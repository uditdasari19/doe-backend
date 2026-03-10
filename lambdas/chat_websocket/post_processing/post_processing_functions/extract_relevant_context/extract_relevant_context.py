from typing import Optional, Any
from llm_utils.gemini import GeminiPro1_5, query_gemini_pro_1_5
from langchain_core.runnables.config import RunnableConfig


async def extract_relevant_context(
    tool_name: str,
    information: Any,
    kwargs: dict,
    config: Optional[RunnableConfig] = None,
) -> Optional[str]:
    """
    Extract relevant information from a larger text based on a specific content focus using LLM.
    Preserves all links along with their context, especially media links (images, videos, etc.).

    Args:
        content_focus (str): The focus area or topic to extract relevant information for
        information (str): The source text containing potential relevant information

    Returns:
        Optional[str]: Extracted relevant information, or None if no relevant information found
    """

    agent_loop_id = kwargs.get("agent_loop_id", None)
    # if we are storing the information in pinecone, we don't need to extract the relevant context since we will return the one line summary anyways.
    if agent_loop_id:
        return information
    configurable = config.get("configurable", {})
    resource_usage_tracker_id = configurable.get("resource_usage_tracker_id", None)
    information = str(information)
    content_focus = kwargs.get("content_focus", "Everything listed is important.")
    prompt = f"""Given the following content focus and information, extract ONLY the relevant information that helps address or relates to the content focus.
    Do not miss any important details that are related to the content focus.
    IMPORTANT: You must ALWAYS preserve:
    - ALL links (URLs) that appear in the text
    - ALL media links (images, videos, YouTube, Vimeo, etc.)
    - Sufficient context around any links to understand what they refer to
    If no relevant information is found, return "None".
    
    Content Focus: {content_focus}
    
    Information:
    {information}
    
    Relevant Information (including all links and media with context):"""

    try:
        response = await GeminiPro1_5(
            resource_usage_tracker_id=resource_usage_tracker_id
        ).ainvoke(prompt)
        return response.content
    except Exception as e:
        print(f"Error extracting relevant context: {str(e)}")
        return None


if __name__ == "__main__":
    # Example with multiple topics and complex query
    complex_text = """
    The global economy showed mixed signals in 2023. The US GDP grew by 2.1% in Q2, 
    while inflation remained elevated at 3.7% in September. The Federal Reserve 
    maintained high interest rates at 5.25-5.50%. Meanwhile, China's economic 
    recovery slowed, with GDP growth of 4.9% in Q3, below expectations of 5.2%.
    
    In technology news, OpenAI released GPT-4 Turbo with a 128k context window
    and reduced pricing. Read the full announcement at https://openai.com/blog/gpt4-turbo-release.
    Microsoft announced new AI features for Windows 11, including Copilot integration,
    demonstrated in this video: https://youtube.com/watch?v=win11copilot. 
    Apple unveiled the iPhone 15 series with USB-C ports, responding to EU regulations.
    See the detailed specs at https://apple.com/iphone-15-specs.
    
    Climate data showed 2023 as the hottest year on record. Global average
    temperatures were 1.2°C above pre-industrial levels. Arctic sea ice reached
    its sixth-lowest extent since satellite monitoring began. View the data visualization
    at https://climate.nasa.gov/2023-temps.jpg.
    """

    print("Query 1: What's happening with the US economy?")
    print(
        extract_relevant_context("What's happening with the US economy?", complex_text)
    )

    print("\nQuery 2: Tell me about recent AI developments")
    print(
        extract_relevant_context("Tell me about recent AI developments", complex_text)
    )
