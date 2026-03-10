from typing import Optional
from langchain_core.tools import tool
from pydantic import Field

from tools.code_assistant.utils.generate_and_execute_java_code import (
    generate_and_execute_java_code,
)

from tools.code_assistant.utils.reuse_code_util import (
    SupportedLanguage,
    query_pinecone,
    upload_to_pinecone,
    check_code_reusability,
)
import requests


@tool
def generate_and_execute_java_code_tool(
    query: str = Field(
        description="The query describing the desired Java code to generate.",
        example="Write a class that implements a linked list with methods to add and remove elements.",
    )
) -> dict:
    """
    Generate Java code based on the given query.

    Takes a text description of desired functionality and generates
    corresponding Java code.

    Args:
        query (str): Natural language description of the Java code
            functionality to generate.

    Returns:
        dict: Contains either the generated code, or error details
            if generation failed.
    """
    print(
        "generate_and_execute_java_code_tool called with query: ",
        query,
    )
    try:
        existing_solutions = query_pinecone(SupportedLanguage.JAVA, query)
        plugin_code = None
        was_code_reused = False

        for existing_solution in existing_solutions:
            if check_code_reusability(
                query, existing_solution["question"]
            ).is_code_reusable:
                print("Reusing code for: ", existing_solution["question"])
                if "generated_code_url" in existing_solution["solution_dict"]:
                    plugin_code_url = existing_solution["solution_dict"][
                        "generated_code_url"
                    ]
                    if plugin_code_url:  # Only proceed if plugin_code_url has a value
                        response = requests.get(plugin_code_url)
                        plugin_code = response.text
                        was_code_reused = True
                        print("Plugin code: ", plugin_code)
                        break

        execution_result = generate_and_execute_java_code(
            query, plugin_code=plugin_code
        )

        if (
            "generated_code_url" in execution_result
            and execution_result["generated_code_url"]
        ):  # Check if URL exists and has value
            if not was_code_reused:
                print("Uploading to Pinecone")
                upload_to_pinecone(SupportedLanguage.JAVA, query, execution_result)

        print("generate_and_execute_java_code_tool: ", execution_result)
        return {"generated_code": execution_result}
    except Exception as error:
        return {"error": f"Code generation failed: {str(error)}"}
