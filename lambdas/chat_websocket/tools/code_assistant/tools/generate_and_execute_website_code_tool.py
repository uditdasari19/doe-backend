from langchain_core.tools import tool
from pydantic import Field

from tools.code_assistant.utils.generate_and_execute_website_code import (
    generate_and_execute_website_code,
)


@tool
def generate_and_execute_website_code_tool(
    code_description: str = Field(
        description="Natural language description of the website code to generate.",
        example="Create a simple webpage with a blue heading and a button that changes background color when clicked.",
    )
) -> dict:
    """
    Generates and executes website code (HTML, CSS, JS) based on a natural language description.

    Takes a text description of desired functionality and generates
    corresponding HTML, CSS, and JavaScript code, which is then served via a local web server.

    Args:
        code_description (str): Natural language description of the website
            functionality to generate and serve.

    Returns:
        dict: Contains either the generated code and web page URL, or error details
            if generation/serving failed.
    """
    print(
        "generate_and_execute_website_code_tool called with code_description: ",
        code_description,
    )
    try:
        execution_result = generate_and_execute_website_code(code_description)
        print("generate_and_execute_website_code: ", execution_result)
        return {"generate_and_execute_website_code": execution_result}
    except Exception as error:
        return {"error": f"Website code generation failed: {str(error)}"}
