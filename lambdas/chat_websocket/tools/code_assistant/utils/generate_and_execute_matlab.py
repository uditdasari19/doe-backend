import textwrap
from llm_config import get_llm, ModelName
from tools.code_assistant.utils.compile_and_execute_code import (
    compile_and_execute_code,
    retry_code_generation,
)


def generate_matlab_code(
    query: str,
    llm,
    last_error: str = None,
    previous_code: str = None,
    helpful_documentation: str = None,
) -> dict:
    """Generate MATLAB code using the LLM"""
    error_context = ""
    if last_error:
        error_context += f"\nPrevious error: {last_error}"
    if previous_code:
        error_context += f"\nPrevious code attempt:\n{previous_code}"

    prompt = f"""
You are an expert assistant specializing in MATLAB programming. Your goal is to help translate mathematical or algorithmic problems into MATLAB code.
You are familiar with MATLAB's syntax and idiomatic conventions.
If required, you can use the following helpful documentation to help you write the code: {helpful_documentation}
CORE PRINCIPLES:
1. Break down the problem into smaller, manageable steps.
2. Write efficient and clear MATLAB code that adheres to its conventions.
3. Handle numerical and matrix operations efficiently.
4. Provide proper indentation and comments for clarity.
5. Ensure the code is free of syntax errors.

SYNTAX FUNDAMENTALS:

Variables and Types:
a = 10;                     % Simple variable assignment
b = 3.14;                   % Floating point number
str = 'Hello, world!';      % String variable

Functions:
function result = calculate_sum(x, y)
    result = x + y;
end

Control Flow:
if a > b
    disp('a is greater than b');
elseif a == b
    disp('a is equal to b');
else
    disp('a is less than b');
end

Loops:
for i = 1:10
    disp(i);
end

while a < 20
    a = a + 1;
end

ARRAY AND MATRIX OPERATIONS:
A = [1, 2, 3; 4, 5, 6; 7, 8, 9];  % Matrix
B = A'                            % Matrix transpose
C = A * B                          % Matrix multiplication

PROOF STRATEGIES:

1. Basic Proofs:
   - Break down the problem logically.
   - Use loops, conditional statements, and matrix operations as needed.

2. Algorithm Design:
   - Decompose the task into functions for modularity.
   - Utilize MATLAB’s built-in functions for efficiency.

TRANSLATION GUIDELINES:

When translating from English to MATLAB:

1. Setup:
   - Declare all variables and types first.
   - Organize code into functions for modularity.

2. Structure:
   - Break down the code into logical blocks (initialization, processing, output).
   - Comment complex steps for clarity.

Important Imports:

Only provide MATLAB code without any explanations or markdown. The main entry point should be in a file named `main.m`.

Example structure:
# Filename: main.m

disp('Hello from main!');

# --- END OF FILE ---

# Filename: helper.m

function result = helper_function()
    result = 'Hello from helper!';
end

# --- END OF FILE ---
"""

    try:
        response = llm.invoke(prompt)
        code = textwrap.dedent(response.content.strip())
        print("code: ", code)
        result = compile_and_execute_code(code, "matlab")

        result_body = result.get("body", "{}")
        if isinstance(result_body, str):
            import json
            result_body = json.loads(result_body)

        if not result_body.get("error"):
            return {
                "generated_code": code,
                "output": result_body.get("output", ""),
                "error": None,
                "visualizations": result_body.get("visualizations", []),
            }

        return {"error": result_body.get("error"), "generated_code": code}

    except Exception as e:
        return {"error": str(e), "generated_code": code if "code" in locals() else None}


def generate_and_execute_matlab_code(
    query: str, helpful_documentation: str = None
) -> dict:
    llm = get_llm(model=ModelName.OPENAI_MINI_LATEST)

    return retry_code_generation(
        query=query,
        generator_func=generate_matlab_code,
        max_retries=10,
        llm=llm,
        helpful_documentation=helpful_documentation,
    )