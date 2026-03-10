import json
import subprocess
import os
from utils.s3_utils import upload_code_to_s3, SupportedLanguage

LEAN_PATHS = [
    "/usr/local/bin/lean",
    "/usr/bin/lean",
    "/lean4/build/release/stage1/bin/lean",
    "/lean4/build/release/stage0/bin/lean"
]

# DEPRECATED: This module is deprecated and will be removed in a future version.
# Please use the JavaScript version in lambdas/execute_lean/executors/execute_lean.js instead.

def execute_lean(code):
    print("execute_lean started")
    print(f"Received code:\n{code}")

    try:    
        # Parse the files
        files = parse_code(code)
        print(f"Parsed files: {files}")

        # Try each possible Lean path
        last_error = None
        for lean_path in LEAN_PATHS:
            try:
                # Write all files
                for filename, content in files.items():
                    print(f"Writing {filename} to temporary file")
                    with open(f"/tmp/{filename}", "w") as f:
                        f.write(content)

                # Get the main file (assuming it's the first one or named main.lean)
                main_file = next(
                    (f for f in files.keys() if f == "main.lean"), next(iter(files.keys()))
                )
                print(f"Executing main file: {main_file}")
                # Execute the Lean file
                cmd = [lean_path, "--run", f"/tmp/{main_file}"]
                print(f"Trying command: {' '.join(cmd)}")

                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=60,
                )

                print(f"stdout: {result.stdout}")
                print(f"stderr: {result.stderr}")

                # If there's an error (non-zero return code), continue to next path
                if result.returncode != 0:
                    last_error = result.stderr or result.stdout
                    continue

                code_url = ""
                error = result.stderr
            
                if(not error):
                    code_url = upload_code_to_s3(code, SupportedLanguage.LEAN.value)

                # If successful, put the output in output field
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
            except FileNotFoundError:
                print(f"Lean not found at {lean_path}, trying next path")
                continue
            except Exception as e:
                print(f"Error executing Lean: {e}, on path: {lean_path}")
                last_error = str(e)
                continue
            finally:
                # Clean up temporary files
                for filename in files.keys():
                    if os.path.exists(f"/tmp/{filename}"):
                        os.remove(f"/tmp/{filename}")
    except Exception as e:
        print(f"Error executing Lean: {e}")
        last_error = str(e)

    print(f"Could not find Lean executable, Lean paths tried: {LEAN_PATHS} and last error: {last_error}")

    # If we get here, none of the paths worked
    return {
        "statusCode": 500,
        "body": json.dumps({"error": last_error or "Could not find Lean executable"}),
    }


def parse_code(code):
    files = {}
    current_file = None
    current_content = []
    try:
        for line in code.split("\n"):
            if line.strip().startswith("# Filename:"):
                if current_file:
                    files[current_file] = "\n".join(current_content)
                current_file = line.split(":")[1].strip()
                current_content = []
            elif line.strip() == "# --- END OF FILE ---":
                if current_file:
                    files[current_file] = "\n".join(current_content)
                current_file = None
                current_content = []
            else:
                if current_file:
                    current_content.append(line)

        if current_file:
            files[current_file] = "\n".join(current_content)
        if(files == {}):
            raise Exception("No files found in the code")
        return files
    except Exception as e:
        print(f"Error parsing code: {e}")
        raise e


# Example usage:
# print(
#     execute_lean(
#         """
# # Filename: main.lean
# import Basic

# def main : IO Unit := do
#   IO.println s!"The factorial of 5 is {factorial 5}"

# #eval main

# # --- END OF FILE ---

# # Filename: Basic.lean
# def factorial (n : Nat) : Nat :=
#   match n with
#   | 0 => 1
#   | n + 1 => (n + 1) * factorial n

# # --- END OF FILE ---
# """
#     )
# )
