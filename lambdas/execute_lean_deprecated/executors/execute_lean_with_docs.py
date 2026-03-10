import json
import os
from pinecone import Pinecone
from lean_pipeline import iterative_tree_search, initialize_and_vectorize_pdf
from execute_gpt4o import query_40_extended
import requests

def execute_lean_with_docs(code, query_doc=True, pdf_path=None):
    """
    Execute Lean code with document retrieval and GPT-4o.
    
    Args:
        code (str): Lean code to execute.
        query_doc (bool): Whether to perform document retrieval.
        pdf_path (str): Path to a PDF file for vectorization (optional).
    """
    namespace = "lean-doc-index"
    # Execute the Lean code
    lean_output = execute_lean(code)
    # Now you can access the dictionary keys properly
    results = lean_output.get("body", {}) 
  
    if isinstance(results, str):
        # If results is a string, parse it into a dictionary
        results = json.loads(results)
    error_message = results.get("error", "")

    if "error" in results:
        pc = Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))
        index_name = 'archival-memory'
        index = pc.Index(index_name)

        print(f"Error encountered: {error_message}")
        docs = []
        if query_doc and pdf_path:
            try:
                # Check if the namespace already exists to avoid re-vectorizing
                index_stats = index.describe_index_stats()
                print("Available namespace", index_stats.get("namespaces", {}))
                if namespace not in index_stats.get("namespaces", {}):
                    print("Namespace not found. Vectorizing PDF...")
                    initialize_and_vectorize_pdf(pdf_path, namespace)
                else:
                    print("Namespace 'lean-doc-index' already exists. Skipping vectorization.")
            except Exception as e:
                print(f"Error checking or creating namespace: {e}")
                return {
                    "statusCode": 500,
                    "body": json.dumps({"error": f"Namespace verification failed: {str(e)}"}),
                }
            # Perform document retrieval
            docs = iterative_tree_search(error_message, namespace)
            print("Relevant documentation retrieved:", docs)
        # Use GPT-4o to provide further interpretation
        gpt_prompt = f"The following Lean code failed with an error:\n\n{code}\n\nError:\n{error_message}\n\n"
        if docs:
            gpt_prompt += f"Relevant documentation:\n{docs}\n\n"
        gpt_prompt += "Please provide a detailed explanation and fix."
        error_resolution = query_40_extended(gpt_prompt)
        error_message += "Error explanation and fix: " + error_resolution
        return {
                "statusCode": 200,
                "body": json.dumps({
                    "error": error_message,
                    "docs": docs,
                    "error_resolution": error_resolution,
                }),
            }
    return lean_output

def execute_lean(code):
    url = "http://ec2-54-163-42-243.compute-1.amazonaws.com:8080/api/run"
    headers = {
        "Content-Type": "application/json"
    }
    payload = {
        "code": code
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()  # Raise an exception for bad status codes
        return response.json()
    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to execute Lean code: {str(e)}")
    