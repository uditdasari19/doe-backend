import textwrap
from llm_config import get_llm, ModelName
from tools.code_assistant.utils.visualizations_checker import check_visualizations
from tools.code_assistant.utils.compile_and_execute_code import (
    compile_and_execute_code,
    retry_code_generation,
)
from tools.code_assistant.utils.find_missing_libraries import find_missing_python_libraries

ALLOWED_LIBRARIES = [
    # Scientific Computing and Data Science Libraries
    "numpy",
    "numpy-stl", 
    "pandas",
    "scipy",
    "matplotlib",
    "seaborn",
    "sympy",
    "sklearn",
    "sklearn.datasets",
    "sklearn.model_selection",
    "sklearn.metrics",
    "xgboost",
    "tensorflow",
    "torch",
    "kaggle",
    "keras",
    "neuraloperator",
    # Visualization Libraries
    "plotly",
    "plotly.graph_objects",
    "bokeh",
    "dash",
    "pygal",
    "trimesh",
    # Graph Libraries
    "networkx",
    "graph_tool",
    # Image Processing Libraries
    "PIL",
    "PIL.Image",
    "PIL.ImageDraw",
    "Pillow",
    "cv2",  # OpenCV
    "imageio",
    "open3d",
    "pyntcloud",
    # Natural Language Processing Libraries
    "spacy",
    "nltk",
    "transformers",
    # Game and Simulation Libraries
    "chess",
    "pygame",
    "turtle",
    "manim",
    # Theorem Provers and Constraint Solvers
    "z3",
    # Others
    "wolframalpha",
    "cairo",
    "tkinter",
    "pycairo",
    # Standard Libraries (safe ones)
    "math",
    "cmath", 
    "random",
    "statistics",
    "itertools",
    "functools",
    "collections",
    "enum",
    "re",
    "json",
    "decimal",
    "fractions",
    "datetime",
    "time",
    "string",
    "difflib",
    "heapq",
    "bisect",
    "multiprocessing",
    "threading",
    "concurrent",
    "requests",
    # Data Formats and Protocols
    "csv",
    "xml",
    "html",
    "email",
    "json",
    "urllib",
    "zipfile",
    "tarfile",
    # Note: Exclude dangerous libraries like 'os', 'sys', 'subprocess', 'shutil', 'io', etc.
]


def generate_python_code(
    query: str,
    llm,
    allowed_libraries_str: str,
    plugin_code: str = None,
    last_error: str = None,
    previous_code: str = None,
) -> dict:
    """Generate Python code using the LLM"""
    error_context = ""
    if last_error:
        error_context += f"\nPrevious error: {last_error}"
    if previous_code:
        error_context += f"\nPrevious code attempt:\n{previous_code}"


    prompt = f"""You are an expert Python programmer. Generate Python code based on the following query:
{query}{error_context}

Important:
- Don't use interactive mode or wait for user input in the code
- Only create images/visualizations if query asks for it.
- Ensure proper indentation and formatting. Use 4 spaces for indentation
- Provide only the Python code without any explanations or surrounding markdown
- Use the following allowed libraries: {allowed_libraries_str}. If needed, other libraries can also be used
- Whenever using libraries or files from your own generated code, always simply do import.
  For example import helper instead of directly using from helper import xyz
  DO NOT Write code which uses round_trip_optimization as this does not exist.
- Include necessary import statements from the allowed list
- Remove `if __name__ == "__main__":` checks. Instead, execute the code directly
- The main entry point of the program should be in a file named `main.py`

Test Case Requirements:
IMPORTANT : We need testcases only incase of some programming query which requires mathematical consideration. 
This is usually when a competitive programming question is asked. In other cases just ignore testcases.
For instance generating a visual or code to download something will not need testcases because you cannot test the image.
Keeping this in mind if you deem fit that testcases are necessary, use the following guidelines.

1. Generate `/tmp/test_cases.txt` with a clear format:
   - First line must contain number of test cases (t)
   - For each test case:
     - Include all input parameters required (one per line)
     - Always include expected output as the last line of each test case
   - Document the exact format in code comments
   
2. Test Case Validation:
   - Code MUST validate actual output against expected output for each test case
   - Throw AssertionError if actual output doesn't match expected output
   - Include both expected and actual output in error messages
   - Stop execution on first test failure by re-raising exceptions
   
3. Test Case Sources:
   - If user provides test cases with expected outputs:
     - Use them exactly as provided
     - Maintain their exact format
     - Validate against their expected outputs
   - If user provides test cases without outputs:
     - Add appropriate expected outputs based on problem requirements
   - If no test cases provided:
     - Generate comprehensive test cases including edge cases
     - Include expected outputs for each case
   
4. Result Format in `/tmp/results.txt`:
   - Start with timestamp
   - For each test case:
     - Case number
     - Input values
     - Expected output
     - Actual output
     - Status (PASSED/FAILED)
     - Error message if failed
   - Stop on first test failure

Other Requirements:
- The Python code should read test cases from `/tmp/test_cases.txt` and process them
- Ensure the code handles edge cases gracefully
- Output results to both console and `/tmp/results.txt`
- Ensure that any imports between files are correctly handled
- Separate different files with the delimiter `# --- END OF FILE ---`
- Save visualizations in the `/tmp/visualizations` folder
- Create necessary directories using Path from pathlib

Here's an example structure:

# Filename: main.py
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Union

def setup_directories() -> None:
    \"""Create necessary directories for output files.\"""
    Path('/tmp/visualizations').mkdir(exist_ok=True)

def process_test_cases(input_path: str, output_path: str) -> None:
    \"""
    Process test cases from input file and validate outputs.
    
    Input format in /tmp/test_cases.txt:
    - First line: number of test cases (t)
    - For each test case:
      - Input parameters (one per line)
      - Last line: expected output
    
    Raises:
        AssertionError: If actual output doesn't match expected output
    \"""
    try:
        with open(input_path, 'r') as f_in, open(output_path, 'w') as f_out:
            f_out.write(f"Execution started at: {{datetime.now()}}\\n\\n")
            
            test_cases = f_in.readlines()
            t = int(test_cases[0].strip())
            current_line = 1
            
            for case in range(t):
                try:
                    # Read input and expected output
                    input_data = helper.parse_input(test_cases[current_line])
                    expected = test_cases[current_line + 1].strip()
                    
                    # Process input
                    result = helper.process_input(input_data)
                    
                    # Validate result
                    if str(result) != expected:
                        raise AssertionError(
                            f"Test case failed:\\n"
                            f"Expected: {{expected}}\\n"
                            f"Got: {{result}}"
                        )
                    
                    # Write results
                    f_out.write(f"Case {{case + 1}}:\\n")
                    f_out.write(f"  Input:  {{input_data}}\\n")
                    f_out.write(f"  Expected: {{expected}}\\n")
                    f_out.write(f"  Output: {{result}}\\n")
                    f_out.write(f"  Status: PASSED\\n\\n")
                    
                    current_line += 2
                    
                except Exception as e:
                    f_out.write(f"Case {{case + 1}} FAILED: {{str(e)}}\\n\\n")
                    raise  # Stop on first failure
                    
    except Exception as e:
        print(f"Fatal error: {{str(e)}}")
        raise

# Main execution
setup_directories()

# Create test cases with expected outputs
test_cases = '''2
5
YES
10
NO'''

with open('/tmp/test_cases.txt', 'w') as f:
    f.write(test_cases)

process_test_cases('/tmp/test_cases.txt', '/tmp/results.txt')
# --- END OF FILE ---

# Filename: helper.py
def parse_input(line: str) -> Any:
    \"""Parse input line into appropriate Python object.\"""
    line = line.strip()
    try:
        return json.loads(line)
    except json.JSONDecodeError:
        try:
            return eval(line)
        except Exception as e:
            raise ValueError(f"Could not parse input: {{line}}") from e

def process_input(data: Any) -> Any:
    \"""
    Process input data and return result.
    Replace this with actual processing logic.
    \"""
    if isinstance(data, (int, float)):
        return data > 5
    else:
        raise ValueError(f"Unsupported input type: {{type(data)}}")
# --- END OF FILE ---
"""


    if plugin_code:
        prompt += "\n\n Important: Here is the existing code that you can use to generate the code: \n" + plugin_code
    try:
        
        response = llm.invoke(prompt)
        code = textwrap.dedent(response.content.strip())
        #print(code)
        missing_python_libraries = find_missing_python_libraries(code, last_error, ALLOWED_LIBRARIES)
        print("Missing python libraries: ", missing_python_libraries)
        result = compile_and_execute_code(code, "python", extra_libraries_to_be_installed=missing_python_libraries)

        result_body = result.get("body", "{}")
        if isinstance(result_body, str):
            import json

            result_body = json.loads(result_body)

        if not result_body.get("error"):
            visualizations = result_body.get("visualizations", [])
            generated_code_url = result_body.get("generated_code_url", "")

            if len(visualizations) > 0:
                check_visualizations_result = check_visualizations(visualizations, query)
                if check_visualizations_result['are_visualizations_complete'] == False:
                    return {
                    "generated_code": code,
                    "output": result_body.get("output", ""),
                    "error": check_visualizations_result["missing_details"],
                    "visualizations": visualizations,
                    }

            return {
                "generated_code": code,
                "output": result_body.get("output", ""),
                "error": None,
                "visualizations": visualizations,
                "generated_code_url": generated_code_url
            }

        return {"error": result_body.get("error"), "generated_code": code}

    except Exception as e:
        return {"error": str(e), "generated_code": code if "code" in locals() else None}


def generate_and_execute_python_code(query: str, plugin_code: str = None) -> dict:
    """
    Generate Python code based on the given query using an LLM.

    Args:
        query (str): The query describing the desired Python code.

    Returns:
        dict: Dictionary containing generated code, execution output and any errors
    """
    llm = get_llm(model=ModelName.OPENAI_MINI_LATEST)
    allowed_libraries_str = ", ".join(ALLOWED_LIBRARIES)

    return retry_code_generation(
        query=query,
        llm=llm,
        generator_func=generate_python_code,
        allowed_libraries_str=allowed_libraries_str,
        plugin_code=plugin_code
    )
