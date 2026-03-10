from typing import Optional
from langchain_core.tools import tool
from pydantic import Field

from tools.code_assistant.utils.generate_and_execute_python_code import (
    generate_and_execute_python_code,
)

from tools.code_assistant.utils.reuse_code_util import (
    SupportedLanguage,
    query_pinecone,
    upload_to_pinecone,
    check_code_reusability,
)
import requests


@tool
def generate_and_execute_python_code_tool(
    code_description: str = Field(
        description="Natural language description of the Python code to generate.",
        example="Write a function that calculates the factorial of a number.",
    )
) -> dict:
    """
    Generates and executes Python code based on a natural language description.

    Takes a text description of desired functionality and generate
    corresponding Python code, which is then executed in a sandboxed environment.

    Args:
        code_description (str): Natural language description of the Python code
            functionality to generate and execute.

    Returns:
        dict: Contains either the generated code and execution results, or error details
            if generation/execution failed.
    """
    print(
        "generate_and_execute_python_code_tool called with code_description: ",
        code_description,
    )
    try:
        existing_solutions = query_pinecone(SupportedLanguage.PYTHON, code_description)
        plugin_code = None
        was_code_reused = False
        for existing_solution in existing_solutions:
            if check_code_reusability(
                code_description, existing_solution["question"]
            ).is_code_reusable:
                print("Reusing code for: ", existing_solution["question"])
                if "generated_code_url" in existing_solution["solution_dict"]:
                    plugin_code_url = existing_solution["solution_dict"][
                        "generated_code_url"
                    ]
                    if plugin_code_url:  # Only proceed if plugin_code_url has a value
                        continue
                    response = requests.get(plugin_code_url)
                    plugin_code = response.text
                    was_code_reused = True
                    print("Plugin code: ", plugin_code)
                    break

        execution_result = generate_and_execute_python_code(
            code_description, plugin_code=plugin_code
        )

        if (
            "generated_code_url" in execution_result
            and execution_result["generated_code_url"]
        ):  # Check if URL exists and has value
            execution_result.pop("generated_code", None)
            if not was_code_reused:
                print("Uploading to Pinecone")
                upload_to_pinecone(
                    SupportedLanguage.PYTHON, code_description, execution_result
                )

        print("generate_and_execute_python_code_results: ", execution_result)
        return {"generate_and_execute_python_code_results": execution_result}
    except Exception as error:
        return {"error": f"Code generation failed: {str(error)}"}
