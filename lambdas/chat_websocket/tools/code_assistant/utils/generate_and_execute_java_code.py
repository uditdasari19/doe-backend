import textwrap
from llm_config import get_llm,ModelName
from tools.code_assistant.utils.compile_and_execute_code import (
    compile_and_execute_code,
    retry_code_generation,
)

ALLOWED_LIBRARIES = ["com.google.code.gson", "org.apache.commons.lang3"]


def generate_java_code(
    query: str,
    llm,
    allowed_libraries_str: str,
    plugin_code: str = None,
    last_error: str = None,
    previous_code: str = None,
) -> dict:
    """Generate Java code using the LLM"""
    error_context = ""
    if last_error:
        error_context += f"\nPrevious error: {last_error}"
    if previous_code:
        error_context += f"\nPrevious code attempt:\n{previous_code}"

    prompt = f"""
You are an expert Java programmer. Generate Java code based on the following query:

{query}{error_context}

Important:

- Ensure proper indentation and formatting. Use 4 spaces for indentation.
- Provide only the Java code without any explanations or surrounding markdown.
- Very important: Only use the following allowed libraries: {allowed_libraries_str}.
- If external libraries are needed, include the import statements, but only from the allowed list.
- Extract only the Java code, removing any surrounding markdown, backticks, comments, or explanations.
- Return only the extracted and formatted Java code, without any additional text, explanations, or surrounding markdown/backticks.
- The main entry point of the program should be in a file named `Main.java`.
- You can create multiple files if needed. Each file should start with `# File: <filename>.java` on the first line.
- Separate different files with the delimiter `# --- END OF FILE ---`.
- Ensure that any imports between files are correctly handled.

Test Case Requirements:
IMPORTANT: Only include test cases when the query involves computations or logical problems requiring validation.
If test cases are necessary, follow these guidelines:

1. Generate the `test_cases.txt` file within the `/tmp` directory automatically. The format should be:
   - The first line must contain the number of test cases (`t`).
   - For each test case:
     - Include all input parameters required (one per line).
     - Always include the expected output as the last line of each test case.
   - Add comments in code explaining the testcases. 

2. Test Case Validation:
   - Code MUST validate actual output against expected output for each test case.
   - Use assertions or exception handling to validate outputs.
   - Include both expected and actual output in error messages.
   - Stop execution on the first test failure by throwing an exception.

3. Test Case Sources:
   - If test cases with expected outputs are provided by the user:
     - Use them exactly as provided.
     - Maintain their exact format.
     - Validate against their expected outputs.
   - If no test cases are provided:
     - Generate comprehensive test cases, including edge cases.
     - Include expected outputs for each case.

4. Result Format in `/tmp/results.txt`:
   - Start with a timestamp.
   - For each test case:
     - Case number.
     - Input values.
     - Expected output.
     - Actual output.
     - Status (PASSED/FAILED).
     - Error message if failed.
   - Stop on the first test failure.

Other Requirements:
- The Java code should read test cases from `/tmp/test_cases.txt` and process them.
- Ensure the code handles edge cases gracefully.
- Output results to both the console and `/tmp/results.txt`.
- Use appropriate file handling methods for reading and writing test cases.
- Create necessary directories using `java.nio.file.Files`.

Example structure:

# File: Main.java
import java.io.*;
import java.nio.file.*;
import java.util.*;

public class Main {{
    public static void main(String[] args) {{
        try {{
            // Setup output directory
            Path outputDir = Paths.get("/tmp");
            if (!Files.exists(outputDir)) {{
                Files.createDirectories(outputDir);
            }}
            // Create test case file in /tmp/test_cases.txt if it doesn't exist
            Path testCaseFile = Paths.get("/tmp", "test_cases.txt");
            // Always write new test cases for debugging
            writeTestCases(testCaseFile);
            // Debug: Print file contents after writing
            System.out.println("File contents after writing:");
            Files.lines(testCaseFile).forEach(System.out::println);
            // Read and process test cases
            TestCaseProcessor.processTestCases(testCaseFile.toString(), "/tmp/results.txt");
        }} catch (Exception e) {{
            System.err.println("Fatal error: " + e.getMessage());
            e.printStackTrace();
        }}
    }}

    private static void writeTestCases(Path testCaseFile) throws IOException {{
        try (BufferedWriter writer = Files.newBufferedWriter(testCaseFile)) {{
            System.out.println("Writing test cases to file...");
            // Write three test cases
            writer.write("3\n"); // Number of test cases
            writer.write("2, 3, -8, 7, -1, 2, 3\n11\n"); // Test Case 1 with expected output
            writer.write("-3, -6, -1, -7\n-1\n"); // Test Case 2 with expected output
            writer.write("1, 2, 3, 4, 5\n15\n"); // Test Case 3 with expected output
            System.out.println("Finished writing test cases");
        }}
    }}
}}

# --- END OF FILE ---
# File: TestCaseProcessor.java
import java.io.*;
import java.util.*;
import java.nio.file.*;
import java.time.LocalDateTime;

class TestCaseProcessor {{
    public static void processTestCases(String inputPath, String outputPath) throws IOException {{
        System.out.println("\\nStarting to read test cases...");

        try (BufferedReader reader = new BufferedReader(new FileReader(inputPath));
             BufferedWriter writer = new BufferedWriter(new FileWriter(outputPath))) {{

            writer.write("Execution started at: " + LocalDateTime.now() + "\\n\\n");

            // Read number of test cases
            String firstLine = reader.readLine();
            System.out.println("First line read from file: '" + firstLine + "'");
            int t = Integer.parseInt(firstLine.trim());
            System.out.println("Number of test cases parsed as: " + t);

            // Debug: Print all lines from file
            System.out.println("\\nAll lines in file:");
            List<String> allLines = Files.readAllLines(Paths.get(inputPath));
            for (String line : allLines) {{
                System.out.println("'" + line + "'");
            }}

            // Process each test case
            for (int caseNum = 1; caseNum <= t; caseNum++) {{
                try {{
                    // Read input and expected output
                    String input = reader.readLine();
                    String expectedOutput = reader.readLine();

                    if (input == null || input.trim().isEmpty()) {{
                        throw new AssertionError("Test case input is empty at case number " + caseNum);
                    }}

                    input = input.trim();
                    int expected = Integer.parseInt(expectedOutput.trim());

                    System.out.println("Test case " + caseNum + ":");
                    System.out.println("  Input: " + input);
                    System.out.println("  Expected: " + expected);

                    // Process the input
                    int[] inputData = Helper.parseInput(input);
                    Helper.Result result = Helper.processInput(inputData);

                    // Verify result matches expected output
                    if (result.maxSum != expected) {{
                        throw new AssertionError("Expected: " + expected + ", but got: " + result.maxSum);
                    }}

                    // Write results to output file
                    writer.write(String.format("Case %d:\\n  Input: %s\\n  Sum: %d\\n  Status: PASSED\\n\\n",
                            caseNum, input, result.maxSum));

                    System.out.println("  Status: PASSED");

                }} catch (AssertionError e) {{
                    String error = "Case " + caseNum + " FAILED: " + e.getMessage() + "\\n\\n";
                    writer.write(error);
                    System.err.println(error);
                    throw e; // Re-throw to stop processing
                }} catch (Exception e) {{
                    String error = "Case " + caseNum + " FAILED: " + e.getMessage() + "\\n\\n";
                    writer.write(error);
                    System.err.println(error);
                    throw new AssertionError("Test case " + caseNum + " failed with error: " + e.getMessage());
                }}
            }}
        }}
    }}
}}

# --- END OF FILE ---
# File: Helper.java
import java.util.*;

public class Helper {{
    static class Result {{
        int maxSum;
        String subarray;

        Result(int maxSum, String subarray) {{
            this.maxSum = maxSum;
            this.subarray = subarray;
        }}
    }}

    public static int[] parseInput(String input) {{
        String[] parts = input.split(",\\s*");
        int[] numbers = new int[parts.length];
        for (int i = 0; i < parts.length; i++) {{
            numbers[i] = Integer.parseInt(parts[i]);
        }}
        return numbers;
    }}

    public static Result processInput(int[] data) {{
        // Perform Kadane's algorithm
        int maxSoFar = data[0];
        int maxEndingHere = data[0];
        int start = 0, end = 0, s = 0;

        for (int i = 1; i < data.length; i++) {{
            if (maxEndingHere < 0) {{
                maxEndingHere = data[i];
                s = i;
            }} else {{
                maxEndingHere += data[i];
            }}

            if (maxEndingHere > maxSoFar) {{
                maxSoFar = maxEndingHere;
                start = s;
                end = i;
            }}
        }}

        // Extract the subarray
        int[] subarray = Arrays.copyOfRange(data, start, end + 1);
        return new Result(maxSoFar, Arrays.toString(subarray));
    }}
}}

# --- END OF FILE ---
"""


    if plugin_code:
        print("Using plugin code for java")
        prompt += "\n\n Important: Here is the existing code that can be refrred while generating code: \n" + plugin_code
    try:
        response = llm.invoke(prompt)
        code = textwrap.dedent(response.content.strip())
        print(code)
        result = compile_and_execute_code(code, "java")

        result_body = result.get("body", "{}")

        if isinstance(result_body, str):
            import json
            result_body = json.loads(result_body)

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


def generate_and_execute_java_code(query: str, plugin_code: str = None) -> dict:
    """
    Generate Java code based on the given query using an LLM.

    Args:
        query (str): The query describing the desired Java code.

    Returns:
        dict: Dictionary containing generated code, execution output and any errors
    """
    llm = get_llm(model=ModelName.OPENAI_MINI_LATEST)
    allowed_libraries_str = ", ".join(ALLOWED_LIBRARIES)

    return retry_code_generation(
        query=query,
        generator_func=generate_java_code,
        llm=llm,
        allowed_libraries_str=allowed_libraries_str,
        plugin_code=plugin_code
    )
