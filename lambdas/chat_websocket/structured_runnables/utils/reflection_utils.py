from llm_config import get_llm, ModelName

def get_reflection_evaluation(input: str, past_steps: list, response: str) -> str:
    """
    Get reflection evaluation using O1 preview system.
    
    Args:
        input (str): Original user query
        past_steps (list): Steps taken to generate response 
        response (str): Generated response to evaluate
        
    Returns:
        str: Evaluation result from O1 preview
        
    Example queries that would need reflection:
    
    - "What are the key differences between Python and Java?"
      (Response omits key steps in the process or contains incorrect scientific facts)
      
    - "What caused World War 2?"
      (Response oversimplifies complex historical events or contains factual errors)
      
    - "How do I make a chocolate cake?"
      (Response misses critical ingredients or steps in the recipe)
      
    - "What are the main cloud providers and their key services?"
      (Response only covers one provider or misrepresents service offerings)
    """
    prompt = """You are a reflection agent that evaluates if a response adequately answers the user's query.

    Your task is to:
    1. Review the user's original query
    2. Review the steps taken and final response generated
    3. Determine if the response fully addresses the user's question
    4. Check for any significant factual errors in the response
    
    Do NOT:
    - Evaluate mathematical calculations or proofs
    - Review code for correctness
    - Nitpick minor details
    
    Only flag responses that:
    - Fail to address core aspects of the user's query
    - Contain major factual inaccuracies
    - Are clearly incorrect or inappropriate
    
    User Query: {input}
    Steps Taken: {past_steps} 
    Generated Response: {response}

    Provide your evaluation in the following format:
    1. Do you think the response is not satisfactory as per user quest and there needs to be significant improvements in it? (true/false)
    2. If yes, provide specific instructions on how to improve the response, including:
       - What additional information needs to be included
       - Which aspects need to be corrected or clarified
       - What approach should be taken to generate a better response
    """
    
    formatted_prompt = prompt.format(
        input=input,
        past_steps=past_steps,
        response=response
    )
    
    return get_llm(model=ModelName.OPENAI_LATEST, reasoning_effort="high").invoke(formatted_prompt)


# print(get_reflection_evaluation(
#     input="What is the capital of India?",
#     past_steps=[],
#     response="New Delhi is the capital of India."
# ))