import json
import subprocess
import os
from utils.s3_utils import upload_code_to_s3, SupportedLanguage

VISUALIZATION_PATH = "/tmp/visualizations"


def execute_java(code):
    print("execute_java started")

    # Create temporary directory for visualizations
    viz_dir = VISUALIZATION_PATH
    os.makedirs(viz_dir, exist_ok=True)

    print("Parsing code for multiple files")
    files = parse_code(code)

    for filename, content in files.items():
        print(f"Writing {filename} to temporary file")
        with open(f"/tmp/{filename}", "w") as f:
            f.write(content)

    # Get all JAR files in the lib directory
    lib_path = "/var/task/lib/*"
    
    print("Compiling Java code")
    # Compile all Java files
    java_files = [f"/tmp/{f}" for f in files.keys() if f.endswith(".java")]
    compile_cmd = ["javac", "-cp", lib_path] + java_files
    compile_result = subprocess.run(compile_cmd, capture_output=True, text=True)

    if compile_result.returncode != 0:
        print(f"Java compilation failed: {compile_result.stderr}")
        return {
            "statusCode": 400,
            "body": json.dumps(
                {"error": f"Compilation error: {compile_result.stderr}"}
            ),
        }

    print("Executing compiled Java code")
    # Execute the compiled Java code with classpath
    try:
        result = subprocess.run(
            ["java", "-cp", f"/tmp:{lib_path}", "Main"],
            capture_output=True,
            text=True,
            timeout=60,
        )
        print("Java execution completed")

        code_url = ""
        error = result.stderr
        
        if(not error):
            print("Uploading java code to s3")
            code_url = upload_code_to_s3(code, SupportedLanguage.JAVA.value)
        return {
            "statusCode": 200,
            "body": json.dumps(
                    {
                        "code": code,
                        "output": result.stdout,
                        "error": error,
                        "generated_code_url": code_url
                    }
                ),
            }
    except subprocess.TimeoutExpired:
        print("Java execution timed out")
        return {
            "statusCode": 408,
            "body": json.dumps({"error": "Execution timed out"}),
        }
    except Exception as e:
        print(f"Java execution failed with error: {str(e)}")
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)}),
        }
    finally:
        # Clean up temporary files
        for filename in files.keys():
            os.remove(f"/tmp/{filename}")
        # Clean up visualization directory
        if os.path.exists(viz_dir):
            for file in os.listdir(viz_dir):
                os.remove(os.path.join(viz_dir, file))
            os.rmdir(viz_dir)


def parse_code(code):
    files = {}
    current_file = None
    current_content = []

    for line in code.split("\n"):
        if line.startswith("# File:"):
            if current_file:
                files[current_file] = "\n".join(current_content)
            current_file = line.split(":")[1].strip()
            current_content = []
        elif line == "# --- END OF FILE ---":
            if current_file:
                files[current_file] = "\n".join(current_content)
            current_file = None
            current_content = []
        else:
            if current_file:
                current_content.append(line)

    if current_file:
        files[current_file] = "\n".join(current_content)

    return files

# print(
#     execute_java(
#         """
# # File: Main.java
# public class Main {
#     public static void main(String[] args) {
#         int number = 100;
#         int result = MathOperations.calculateSquare(number);
#         System.out.println("Square of " + number + " is: " + result);
#     }
# }

# # --- END OF FILE ---

# # File: MathOperations.java
# public class MathOperations {
#     public static int calculateSquare(int number) {
#         return number * number;
#     }
# }

# # --- END OF FILE ---
# """
#     )
# )
