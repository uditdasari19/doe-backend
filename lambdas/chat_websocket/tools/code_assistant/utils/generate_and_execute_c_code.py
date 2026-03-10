import textwrap
from llm_config import get_llm, ModelName
from tools.code_assistant.utils.compile_and_execute_code import (
    compile_and_execute_code,
    retry_code_generation,
)

# List of allowed external libraries based on C requirements
ALLOWED_C_LIBRARIES = ["glibc", "zlib"]


def generate_c_code(
    query: str,
    llm,
    allowed_libraries_str: str,
    plugin_code: str = None,
    last_error: str = None,
    previous_code: str = None,
) -> dict:
    """Generate C code using the LLM"""
    error_context = ""
    if last_error:
        error_context += f"\nPrevious error: {last_error}"
    if previous_code:
        error_context += f"\nPrevious code attempt:\n{previous_code}"

    prompt = f'''
You are an expert C programmer. Generate C code based on the following query:

{query}{error_context}

Requirements:

1. Code Structure and Style:
   - Use consistent 4-space indentation
   - Follow standard C coding conventions
   - Include appropriate error handling
   - Add necessary documentation comments

2. Library Usage:
   - Only use these allowed libraries: {allowed_libraries_str}
   - Include required headers only from the allowed list
   - Place all #include statements at the beginning of files

3. File Organization:
   - Main program entry in 'main.c'
   - Start each file with '# Filename: <filename>.c'
   - Separate files with '# --- END OF FILE ---'
   - Ensure proper header guards and include dependencies

4. Input/Output Handling:
   - Validate all input parameters
   - Handle file operations safely with error checking
   - Clean up temporary files after use

5. Test Case Management:
   Only include test cases for computational or logical problems requiring validation.
   When needed:

   a) Test Case File Structure ('/tmp/test_cases.txt'):
      - Line 1: Number of test cases (t)
      - For each test case:
        * Input parameters (one per line)
        * Expected output (last line)

   b) Results Output ('/tmp/results.txt'):
      - Timestamp header
      - For each test case:
        * Case number
        * Input values
        * Expected output
        * Actual output
        * Status (PASSED/FAILED)

Example Implementation:

# Filename: main.c
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <assert.h>
#include "solution.h"

void run_tests(void);
void create_test_cases(void);
void cleanup_files(void);

int main(void) {{
    create_test_cases();
    run_tests();
    cleanup_files();
    return EXIT_SUCCESS;
}}

void run_tests(void) {{
    FILE *test_file = fopen("/tmp/test_cases.txt", "r");
    FILE *results = fopen("/tmp/results.txt", "w");
    
    if (!test_file || !results) {{
        perror("Error opening test files");
        exit(EXIT_FAILURE);
    }}
    
    time_t now = time(NULL);
    fprintf(results, "Test execution started: %s\\n", ctime(&now));
    
    int test_count;
    if (fscanf(test_file, "%d\\n", &test_count) != 1) {{
        fprintf(stderr, "Error reading test count\\n");
        exit(EXIT_FAILURE);
    }}
    
    for (int i = 1; i <= test_count; i++) {{
        int input_value;
        int expected_output;
        if (fscanf(test_file, "%d\\n%d\\n", &input_value, &expected_output) != 2) {{
            fprintf(stderr, "Error reading test case %d\\n", i);
            exit(EXIT_FAILURE);
        }}
        
        int actual_output = solve_problem(input_value);
        
        fprintf(results, "Test Case %d:\\n", i);
        fprintf(results, "  Input: %d\\n", input_value);
        fprintf(results, "  Expected Output: %d\\n", expected_output);
        fprintf(results, "  Actual Output: %d\\n", actual_output);
        
        if (actual_output == expected_output) {{
            fprintf(results, "  Status: PASSED\\n\\n");
        }} else {{
            fprintf(results, "  Status: FAILED\\n");
            fprintf(results, "  Error: Expected %d but got %d\\n\\n", 
                    expected_output, actual_output);
            fclose(test_file);
            fclose(results);
            exit(EXIT_FAILURE);
        }}
    }}
    
    fclose(test_file);
    fclose(results);
}}

void create_test_cases(void) {{
    FILE *file = fopen("/tmp/test_cases.txt", "w");
    if (!file) {{
        perror("Error creating test cases file");
        exit(EXIT_FAILURE);
    }}
    
    fprintf(file, "3\\n");          // Number of test cases
    fprintf(file, "2\\n4\\n");       // Test case 1: input and expected output
    fprintf(file, "5\\n10\\n");      // Test case 2: input and expected output
    fprintf(file, "7\\n14\\n");      // Test case 3: input and expected output
    
    fclose(file);
}}

void cleanup_files(void) {{
    remove("/tmp/test_cases.txt");
    remove("/tmp/results.txt");
}}

# --- END OF FILE ---

# Filename: solution.h
#ifndef SOLUTION_H
#define SOLUTION_H

int solve_problem(int input);

#endif // SOLUTION_H

# --- END OF FILE ---

# Filename: solution.c
#include "solution.h"

int solve_problem(int input) {{
    // Implement your solution here
    return input * 2;  // Example implementation
}}

# --- END OF FILE ---

Return only the complete, properly formatted C code without any additional explanations or markdown.
'''


    if plugin_code:
        print("Using plugin code for C")
        prompt += "\n\n Important: Here is the existing code that can be refrred while generating code: \n" + plugin_code
    try:
        response = llm.invoke(prompt)
        code = textwrap.dedent(response.content.strip())
        result = compile_and_execute_code(code, "c")

        result_body = result.get("body", "{}")
        if isinstance(result_body, str):
            import json

            result_body = json.loads(result_body)

        print("*************", result_body)

        if not result_body.get("error"):
            generated_code_url = result_body.get("generated_code_url", "")
            return {
                "generated_code": code,
                "generated_code_url": generated_code_url,
                "output": result_body.get("output", ""),
                "error": None,
            }

        return {"error": result_body.get("error"), "generated_code": code}

    except Exception as e:
        return {"error": str(e), "generated_code": code if "code" in locals() else None}


def generate_and_execute_c_code(query: str, plugin_code: str = None) -> dict:
    """
    Generate C code based on the given query using an LLM.

    Args:
        query (str): The query describing the desired C code.

    Returns:
        dict: Dictionary containing generated code, execution output and any errors
    """
    llm = get_llm(model=ModelName.OPENAI_MINI_LATEST)
    allowed_libraries_str = ", ".join(ALLOWED_C_LIBRARIES)

    return retry_code_generation(
        query=query,
        generator_func=generate_c_code,
        llm=llm,
        allowed_libraries_str=allowed_libraries_str,
        plugin_code=plugin_code
    )


# print(
#     generate_and_execute_c_code(
#         """Generate C code  Write a c program for 
# Create a program that reads a predefined text file (file.txt).
# Count the number of words and characters in the file.
# Assume the file content is hardcoded or part of the program's test environment"""
#     )
# )
