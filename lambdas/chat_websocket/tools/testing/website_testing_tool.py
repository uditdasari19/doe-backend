from typing import Annotated
from langchain_core.tools import tool
from tools.testing.website_testing import run_website_test_suite

from dynamic_tool_wrapper.dynamic_tool_wrapper import DynamicToolWrapper



@tool
def website_testing_tool(
    website_url: Annotated[
        str,
        "The url of website which must be tested.",
    ]
) -> str:
    """
    This is used to perform website testing. This serves two use-cases:
    1. This can be used to test any website that user requests.
    2. This MUST be used to test for any website we generate.
    
    Args:
        query (str): The url of website which must be tested. 
                    Example url:
                    1. https://www.saucedemo.com/ 
                    2. https://web-projects-codegen.s3.us-east-1.amazonaws.com/project_18eb7e33ada548d091403c23c729d0bb/index.html
        
    Returns:
        str: String containing whether website passed the tests or not.
    """
    return run_website_test_suite(website_url)


TOOLS = [
    DynamicToolWrapper(tool=tool)  # Directly pass the tool instance
    for tool in  [
        website_testing_tool
    ]
]