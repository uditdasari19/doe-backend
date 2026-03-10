import openai
from typing import List

def check_visualizations(visualization_urls: List[str], query: str) -> bool:
    """
    Check if the visualizations satisfy the given query by analyzing their content.
    Passes all visualization URLs at once to evaluate if they collectively satisfy the query.
    
    Args:
        visualization_urls (List[str]): List of URLs pointing to visualization images
        query (str): The query/requirement to check against the visualizations
        
    Returns:
        bool: True if visualizations satisfy the query, False otherwise
    """
    client = openai.OpenAI()

    # Create content list with all images and evaluation instructions
    content = [{"type": "text", "text": f"""Please analyze these visualizations and determine if they satisfy the visualization requirements in this query: "{query}".
    Focus only on the visualization/graphical output requirements mentioned in the query, ignoring any code generation or other non-visual aspects.
    Describe what each visualization shows and how it relates to the visualization requirements.
    
    After your analysis, evaluate if these visualizations collectively satisfy just the visualization requirements.
    
    Consider:
    1. Do the visualizations contain all graphical elements specifically requested in the query?
    2. If any visualization aspect mentioned in the query is not addressed by any visualization, consider it a failure
    3. Are all visualization requirements from the query met by the set of visualizations as a whole?
    
    If ANY visualization aspect mentioned in the query is missing or not adequately addressed, you MUST explicitly list out those missing aspects in your response along with instructions on how to improve.
    Keep the output concise and do not include too many details.
    
    End your response with a new line containing ONLY the word 'true' if ALL visualization requirements are satisfied, or 'false' if any visualization aspect is missing.
    Be lenient in your evaluation, but ensure to document any missing visualization requirements."""}]
    
    # Add all image URLs to content
    for url in visualization_urls:
        content.append({
            "type": "image_url",
            "image_url": {"url": url}
        })

    messages = [{"role": "user", "content": content}]

    # Get analysis and evaluation in single call
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=messages
    )
    
    full_response = response.choices[0].message.content
    result = full_response.splitlines()[-1].lower().strip()

    if result.lower() == 'false':

        return {
            "are_visualizations_complete": False,
            "missing_details": full_response
        }

    else:
        print("Visualizations check passed")
        return {
            "are_visualizations_complete": True,
            "missing_details": ""
        }