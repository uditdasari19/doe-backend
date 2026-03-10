from typing import Optional
from langchain_core.tools import tool
from pydantic import Field

from tools.code_assistant.utils.generate_and_execute_mathematica_code import (
    generate_and_execute_mathematica_code,
)


@tool
def generate_and_execute_mathematica_code_tool(
    code_description: str = Field(
        description="Natural language description of the Mathematica code to generate.",
        example="Prove that the sum of two even numbers is even using Mathematica theorem prover.",
    ),
    helpful_documentation: str = Field(
        description="Helpful documentation for the Mathematica code to generate. https://reference.wolfram.com/language/WolframClientForPython/",
    ),
) -> dict:
    """
    Generates and executes Mathematica code based on a natural language description.

    Takes a text description of desired functionality and generates
    corresponding Mathematica code, which is then executed in the Mathematica environment.

    Args:
        code_description (str): Natural language description of the Mathematica code
            functionality to generate and execute.

    Returns:
        dict: Contains either the generated code and execution results, or error details
            if generation/execution failed.
    """
    # print(
    #     "generate_and_execute_mathematica_code_tool called with code_description: ",
    #     code_description,
    # )
    try:
        execution_result = generate_and_execute_mathematica_code(
            code_description, helpful_documentation
        )
        print(
            "generate_and_execute_mathematica_code_results: ",
            execution_result,
        )
        return {"execution_results": execution_result}
    except Exception as error:
        return {"error": f"Code generation failed: {str(error)}"}


# print(
#     generate_and_execute_mathematica_code_tool(
#         "write a function to calculate gcd of 2 numbers and execute it for sample examples",
#         "https://mathematica-lang.org/documentation/",
#     )
# )
