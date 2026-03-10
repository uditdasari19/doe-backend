import json
import subprocess
import os
from utils.s3_utils import upload_code_to_s3, SupportedLanguage

COQ_PATHS = [
    "/usr/local/bin/coqc",
    "/usr/bin/coqc",
    # Add other paths as needed
]

def execute_coq(code):
    print("execute_coq started")
    print(f"Received code:\n{code}")

    # Parse the files
    files = parse_code(code)

    # Try each possible Coq path
    last_error = None
    for coq_path in COQ_PATHS:
        try:
            # Write all files
            for filename, content in files.items():
                print(f"Writing {filename} to temporary file")
                with open(f"/tmp/{filename}", "w") as f:
                    f.write(content)

            # Compile all dependency files first
            for filename in files.keys():
                if filename != "main.v":
                    dep_cmd = [coq_path, f"/tmp/{filename}"]
                    print(f"Compiling dependency: {' '.join(dep_cmd)}")
                    dep_result = subprocess.run(
                        dep_cmd,
                        capture_output=True,
                        text=True,
                        timeout=60,
                        env={
                            **os.environ,
                            "COQLIB": "/usr/local/lib/coq",
                            "OCAMLFIND_CONF": "/root/.opam/4.14.1/lib/findlib.conf"
                        }
                    )
                    if dep_result.returncode != 0:
                        raise Exception(f"Dependency compilation failed: {dep_result.stderr}")

            # Execute the main Coq file
            main_file = next(
                (f for f in files.keys() if f == "main.v"), next(iter(files.keys()))
            )

            cmd = [coq_path, f"/tmp/{main_file}"]
            print(f"Trying command: {' '.join(cmd)}")

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60,
                env={
                    **os.environ,
                    "COQLIB": "/usr/local/lib/coq",
                    "OCAMLFIND_CONF": "/root/.opam/4.14.1/lib/findlib.conf"
                }
            )

            print(f"stdout: {result.stdout}")
            print(f"stderr: {result.stderr}")

            if result.returncode != 0:
                last_error = result.stderr or result.stdout
                continue
            print("Uploading Coq code to s3")
            code_url = ""
            error = result.stderr
        
            if(not error):
                code_url = upload_code_to_s3(code, SupportedLanguage.COQ.value)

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
            print(f"Coq not found at {coq_path}, trying next path")
            continue
        except Exception as e:
            last_error = str(e)
            continue
        finally:
            # Clean up temporary files
            for filename in files.keys():
                if os.path.exists(f"/tmp/{filename}"):
                    os.remove(f"/tmp/{filename}")

    return {
        "statusCode": 500,
        "body": json.dumps({"error": last_error or "Could not find Coq executable"}),
    }




def parse_code(code):
    """
    Parses a block of code into separate files based on delimiters in the text.

    Args:
        code (str): Multi-file code text with delimiters marking file boundaries.

    Returns:
        dict: A dictionary where keys are filenames and values are code content.
    """
    files = {}
    current_file = None
    current_content = []

    for line in code.split("\n"):
        # Detect file header
        if line.strip().startswith("# Filename:"):
            # If already tracking a file, save its content
            if current_file:
                files[current_file] = "\n".join(current_content)
            # Start a new file
            current_file = line.split(":")[1].strip()
            current_content = []  # reset content for the new file
        # Detect end of file marker
        elif line.strip() == "# --- END OF FILE ---":
            if current_file:
                files[current_file] = "\n".join(current_content)
            current_file = None
            current_content = []  # reset content
        else:
            # Append line to current file's content
            if current_file:
                current_content.append(line)

    # Add the last file if needed
    if current_file:
        files[current_file] = "\n".join(current_content)

    return files

