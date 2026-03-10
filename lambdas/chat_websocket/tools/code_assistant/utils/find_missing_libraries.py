from llm_config import get_llm, ModelName
from pydantic import BaseModel
from typing import List

def find_missing_python_libraries(code, error, installed_libraries):
    class MissingLibraries(BaseModel):
        """Return list of missing Python libraries."""
        missing_libraries: List[str]

    llm = get_llm()

    prompt = f"""
                Given this Python code:
                {code}

                Error message (if any):
                {error}

                Currently installed libraries:
                {', '.join(installed_libraries)}

                Please analyze the code and error message to determine which Python libraries are missing and need to be installed via pip.

                Important:
                - Return ONLY library names that appear in import statements in the code but are NOT in the installed libraries list
                - Do NOT include built-in Python libraries
                - Do NOT include submodules of already installed packages
                - Do NOT include filename such as helper in missing libraries
            """

    response = llm.with_structured_output(MissingLibraries).invoke(prompt)
    return response.missing_libraries
