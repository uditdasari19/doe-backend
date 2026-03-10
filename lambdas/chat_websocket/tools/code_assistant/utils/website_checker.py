from tools.testing.website_testing import run_website_test_suite
from typing import Any
import openai
    

def execute_website_testing(website_url:str) -> Any:
    testing_response = run_website_test_suite(website_url)
    client = openai.OpenAI()
    
    # Create content list with all images and evaluation instructions
    content = [{"type": "text", "text": f"""Please analyze the website testing response "{testing_response}".
    After your analysis, evaluate if the testing response suggests that testcases are successfully passed or not.
    
    
    If the final verdict is failing you MUST explicitly list out those failing testcases and their reasoning.
    Keep the output concise and do not include too many details.
    
    End your response with a new line containing ONLY the word 'true' if testcases are passing, or 'false' if geenral verdict is failing.
    Be lenient in your evaluation."""}]    

    messages = [{"role": "user", "content": content}]

    # Get analysis and evaluation in single call
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=messages
    )
    
    full_response = response.choices[0].message.content
    result = full_response.splitlines()[-1].lower().strip()
    print(full_response)
    if result.lower() == 'false':

        return {
            "are_testcases_passing": False,
            "failing_testcases": full_response
        }

    else:
        print("Website Testcases passed")
        return {
            "are_testcases_passing": True,
            "failing_testcases": ""
        }