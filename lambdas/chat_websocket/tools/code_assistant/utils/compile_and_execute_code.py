from typing import Any, Dict, List
from tools.code_assistant.utils.compile_and_execute_mathematica_code import compile_and_execute_mathematica_code
import boto3
import json
import requests

LEAN_EXECUTOR_URL = "http://ec2-54-163-42-243.compute-1.amazonaws.com:8080/api/run"

def compile_and_execute_code(code: str, language: str, extra_libraries_to_be_installed = []) -> Dict[str, Any]:
   
    if language == "lean":
        return compile_and_execute_lean_code(code)
    if language == "coq":
        return compile_and_execute_coq_code(code)
    if language == "mathematica":
        return compile_and_execute_mathematica_code(code)

    lambda_client = boto3.client("lambda")
    payload = {"code": code, "language": language, "extra_libraries": extra_libraries_to_be_installed}
    response = lambda_client.invoke(
        FunctionName="executeCode",
        InvocationType="RequestResponse",
        Payload=json.dumps(payload),
    )

    result = json.loads(response["Payload"].read())
    print("result: ", result)

    return result


# def compile_and_execute_lean_code(code: str) -> Dict[str, Any]:
#     lambda_client = boto3.client("lambda")

#     payload = {"code": code}

#     response = lambda_client.invoke(
#         FunctionName="executeLean",
#         InvocationType="RequestResponse",
#         Payload=json.dumps(payload),
#     )

#     result = json.loads(response["Payload"].read())
#     # print("compile_and_execute_lean_codresult: ", result)
#     return result

def compile_and_execute_lean_code(code: str) -> Dict[str, Any]:

    headers = {
        "Content-Type": "application/json"
    }
    payload = {
        "code": code
    }
    
    try:
        response = requests.post(LEAN_EXECUTOR_URL, json=payload, headers=headers)
        print("response: ", response.json())
        return response.json()
    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to execute Lean code: {str(e)}")
    
def compile_and_execute_coq_code(code: str) -> Dict[str, Any]:
    lambda_client = boto3.client("lambda")

    payload = {"code": code}

    response = lambda_client.invoke(
        FunctionName="executeCoq",
        InvocationType="RequestResponse",
        Payload=json.dumps(payload),
    )

    result = json.loads(response["Payload"].read())
    return result


def retry_code_generation(
    query: str, generator_func, max_retries: int = 5, **kwargs
) -> dict:
    """
    Generic retry function for code generation and execution.

    Args:
        query (str): The query describing the desired code
        generator_func (callable): Function that generates and executes code
        max_retries (int): Maximum number of retry attempts
        **kwargs: Additional arguments to pass to generator_func

    Returns:
        dict: Dictionary containing generated code, execution output and any errors
    """
    attempt = 0
    last_error = None
    previous_code = None

    while attempt < max_retries:
        print("********* Calling generator func attempt **********", attempt)
        result = generator_func(
            query=query, last_error=last_error, previous_code=previous_code, **kwargs
        )

        if "error" not in result or result["error"] is None or result["error"] == "":
            result["attempts"] = attempt + 1
            return result
        last_error = result["error"]
        previous_code = result["generated_code"]
        print("On attempt: ", attempt, " result: ", result)
        attempt += 1

    return {
        "generated_code": (
            previous_code if previous_code else "# Error: Unable to generate code"
        ),
        "output": None,
        "error": last_error,
        "attempts": attempt,
    }
