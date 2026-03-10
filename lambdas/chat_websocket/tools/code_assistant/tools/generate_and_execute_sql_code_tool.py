from typing import Optional
from langchain_core.tools import tool
from pydantic import Field

from tools.code_assistant.utils.generate_and_execute_sql_code import (
    generate_and_execute_sql_code,
)


@tool
def generate_and_execute_sql_code_tool(
    code_description: str = Field(
        description="Natural language description of the Sql code to generate.",
        example="Prove that the sum of two even numbers is even using Sql theorem prover.",
    ),
    helpful_documentation: str = Field(
        description="Helpful documentation for the Sql code to generate.",
    ),
) -> dict:
    """
    Generates and executes Sql code based on a natural language description.

    Takes a text description of desired functionality and generates
    corresponding Sql code, which is then executed in the Sql environment.

    Args:
        code_description (str): Natural language description of the Sql code
            functionality to generate and execute.

    Returns:
        dict: Contains either the generated code and execution results, or error details
            if generation/execution failed.
    """
    try:
        execution_result = generate_and_execute_sql_code(
            code_description, helpful_documentation
        )
        print(
            "generate_and_execute_sql_code_results: ",
            execution_result,
        )
        return {"execution_results": execution_result}
    except Exception as error:
        return {"error": f"Code generation failed: {str(error)}"}


# Example call:
# print(
#     generate_and_execute_sql_code_tool(
#         "write a proof that shows if n is even, then n+2 is also even",
#         "https://sql.inria.fr/documentation",
#     )
# )
