import json
import subprocess
import os
from utils.s3_utils import upload_code_to_s3, SupportedLanguage

VISUALIZATION_PATH = "/tmp/visualizations"


def execute_c(code):
    print("execute_c started")

    # Create temporary directory for visualizations
    viz_dir = VISUALIZATION_PATH
    os.makedirs(viz_dir, exist_ok=True)

    # Mapping of development package names to their linker library names
    lib_mapping = {
        "glibc-devel": "c",  # links with -lc
        "zlib-devel": "z",  # links with -lz
        # Add more mappings as needed
    }

    # Convert mapped libraries directly to linker flags
    linker_flags = [f"-l{lib}" for lib in lib_mapping.values()]

    print("Parsing code for multiple files")
    files = parse_code(code)

    for filename, content in files.items():
        print(f"Writing {filename} to temporary file")
        with open(f"/tmp/{filename}", "w") as f:
            f.write(content)

    # Compile all C files
    c_files = [f"/tmp/{f}" for f in files.keys() if f.endswith(".c")]
    compile_cmd = ["gcc"] + c_files + ["-o", "/tmp/code"] + linker_flags
    print(f"Compiling with command: {' '.join(compile_cmd)}")  # Debug log

    compile_result = subprocess.run(compile_cmd, capture_output=True, text=True)

    if compile_result.returncode != 0:
        print(f"C compilation failed: {compile_result.stderr}")
        return {
            "statusCode": 400,
            "body": json.dumps(
                {"error": f"Compilation error: {compile_result.stderr}"}
            ),
        }

    print("Executing compiled C code")
    # Execute the compiled C code
    try:
        result = subprocess.run(
            ["/tmp/code"], capture_output=True, text=True, timeout=60
        )
        print("C execution completed")
        print("Uploading C code to s3")
        code_url = ""
        error = result.stderr
        
        if(not error):
            code_url = upload_code_to_s3(code, SupportedLanguage.C.value)

        return {
            "statusCode": 200,
            "body": json.dumps(
                {
                    "generated_code": code,
                    "output": result.stdout,
                    "error": error,
                    "generated_code_url": code_url
                }
            ),
        }
    except subprocess.TimeoutExpired:
        print("C execution timed out")
        return {
            "statusCode": 408,
            "body": json.dumps({"error": "Execution timed out"}),
        }
    except Exception as e:
        print(f"C execution failed with error: {str(e)}")
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)}),
        }
    finally:
        # Clean up temporary files
        for filename in files.keys():
            os.remove(f"/tmp/{filename}")
        os.remove("/tmp/code")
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
        if line.startswith("# Filename:"):  # Changed from "// Filename:"
            if current_file:
                files[current_file] = "\n".join(current_content)
            current_file = line.split(":")[1].strip()
            current_content = []
        elif line == "# --- END OF FILE ---":  # Changed from "// --- END OF FILE ---"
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
#     execute_c(
#         """
# # Filename: main.c
# #include <stdio.h>
# #include "square.h"

# int main() {
#     int number = 100;
#     int result = calculate_square(number);
#     printf("Square of %d is %d\\n", number, result);
#     return 0;
# }

# # --- END OF FILE ---

# # Filename: square.c
# #include "square.h"

# int calculate_square(int num) {
#     return num * num;
# }

# # --- END OF FILE ---

# # Filename: square.h
# #ifndef SQUARE_H
# #define SQUARE_H

# int calculate_square(int num);

# #endif

# # --- END OF FILE ---
# """
#     )
# )
