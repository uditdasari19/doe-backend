import os
import openai
import json
import re 
import subprocess
from langchain_core.tools import tool
from tools.code_assistant.tools.generate_and_execute_python_code_tool import generate_and_execute_python_code_tool
from pinecone import Pinecone
from get_vector_embeddings import get_vector_embeddings
from pinecone.exceptions import PineconeApiAttributeError

client = openai.OpenAI()

def extract_code(text):
    # Regular expression to find code between ```python and ```
    pattern = r'```python(.*?)```'
    matches = re.findall(pattern, text, re.DOTALL)
    return matches[0]

def execute_code_snippet(code_snippet):
    try:
        # Write the code snippet to a temporary file
        with open("temp_code.py", "w") as file:
            file.write(code_snippet)
        
        # Execute the temporary file
        result = subprocess.run(["python", "temp_code.py"], capture_output=True, text=True)
        
        # Return the output
        return result.stdout
    except Exception as e:
        return str(e)
    finally: # Delete the temporary file 
        if os.path.exists("temp_code.py"): 
            os.remove("temp_code.py")

def read_from_pinecone(query):
    pc = Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))
    index = pc.Index('generated-code')
    print("Retrieving api-docs tool called")
    vector = get_vector_embeddings(query)
    try:
        results = index.query(vector=vector, top_k=5, namespace="api-docs", include_metadata=True)
    except PineconeApiAttributeError as e:
        return "No api docs found for this query."
    except Exception as e:
        print("Retrieving api doc error: ", e)
        return str(e)

    if len(results.get('matches', [])) == 0:
        return "No api docs found for this context for this user."

    response = {}
    for result in results['matches']:
        text = result['metadata']['text']
        response.update(json.loads(text))
    return response

# Function to use LLM to browse documentation dynamically
def analyze_documentation(query, documentation_json):
    try:
        prompt = f"""API Documentation: {(documentation_json)}
        Query: {query}
        Generate Python code to satisfy the query using the given API documentation.
        There can be a sequence in which API calls could be made to satisfy the query. 
        Documentation contains api's authentication field name as 'api_key_env' which is name of environment variable which gives authentication token.
        Add more context about headers and authentication halping code to be more accurate.
        If some fields are not availabe in documentation try to find and add most accurate values for those Eg. marker names etc.
        """
        content = [{"type": "text", "text": prompt}]
        messages = [{"role": "user", "content": content}]

        response = client.chat.completions.create(
            model="gpt-4",
            messages=messages
        )
        return response
    except Exception as e:
        return f"Error using LLM: {e}"

# Main function to find the best API call
@tool
def find_best_api_call(query : str) -> str:
    '''
    Tool to find information about some query based on information available from supported API's.
    This tool might not have accurate API calls to satisfy the query but worth giving a try to extract information to enhance the response quality.
    Args:
        query(str): a very simple query string.
    
    Returns:
        str: String response to the query if answer was found or a statement that no relavent API calls were made.

    '''
    relavent_apis_json = read_from_pinecone(query)
    print(relavent_apis_json)

    if isinstance(relavent_apis_json, dict):
        llm_response = analyze_documentation(query, json.dumps(relavent_apis_json))
        print(llm_response.choices[0].message.content)

        execution_response = execute_code_snippet(extract_code(llm_response.choices[0].message.content))

        return execution_response

    return "No suitable API endpoint found"

print(find_best_api_call('average price of natural gas in US in march 2023 and search endpoints'))
