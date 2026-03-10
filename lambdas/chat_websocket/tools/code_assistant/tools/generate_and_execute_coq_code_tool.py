from typing import Optional
from langchain_core.tools import tool
from pydantic import Field

from tools.code_assistant.utils.generate_and_execute_coq_code import (
    generate_and_execute_coq_code,
)


from typing import Optional


@tool
def generate_and_execute_coq_code_tool(
    code_description: str = Field(
        description="Natural language description of the Coq code to generate.",
        example="Prove that the sum of two even numbers is even using Coq theorem prover.",
    ),
    helpful_documentation: Optional[str] = Field(
        default=None,
        description="Helpful documentation for the Coq code to generate.",
    ),
) -> dict:
    """
    Generates and executes Coq code based on a natural language description.

    Takes a text description of desired functionality and generates
    corresponding Coq code, which is then executed in the Coq environment.

    Args:
        code_description (str): Natural language description of the Coq code
            functionality to generate and execute.

    Returns:
        dict: Contains either the generated code and execution results, or error details
            if generation/execution failed.
    """
    try:
        execution_result = generate_and_execute_coq_code(
            code_description, helpful_documentation
        )
        print(
            "generate_and_execute_coq_code_results: ",
            execution_result,
        )
        return {"execution_results": execution_result}
    except Exception as error:
        return {"error": f"Code generation failed: {str(error)}"}


# Example call:
# print(
#     generate_and_execute_coq_code_tool(
#         "write a proof that shows if n is even, then n+2 is also even",
#         "https://coq.inria.fr/documentation",
#     )
# )
