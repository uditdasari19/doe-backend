import subprocess
import json
import os


def execute_matlab(code):
    print("execute_matlab started")
    print(f"Received code:\n{code}")
    files = parse_code(code)

    try:
        for filename, content in files.items():
            print(f"Writing {filename} to temporary file")
            with open(f"/tmp/{filename}", "w") as f:
                f.write(content)

        cmd = ["octave", "--no-gui", "--quiet",
               "--eval", "addpath('/tmp'); run('main.m');"]
        print(f"Executing command: {' '.join(cmd)}")

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=60
        )

        stdout = result.stdout
        stderr = result.stderr

        if result.returncode == 0:
            return {
                "statusCode": 200,
                "body": json.dumps({"output": stdout, "error": ""})
            }

        return {
            "statusCode": 500,
            "body": json.dumps({"output": stdout, "error": stderr})
        }

    except FileNotFoundError:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": "Octave executable not found"})
        }

    except subprocess.TimeoutExpired:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": "Execution timeout expired"})
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }

    finally:
        for filename in files.keys():
            temp_path = f"/tmp/{filename}"
            if os.path.exists(temp_path):
                os.remove(temp_path)


def parse_code(code):
    files = {}
    current_file = None
    current_content = []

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

    return files


# Example usage:
# print(
#     execute_matlab(
#         """
# # Filename: main.m
# addpath('/tmp');
# disp('Running main script');
# a = 10;
# b = 20;
# result = calculate_sum(a, b);
# disp(['The sum of ', num2str(a), ' and ', num2str(b), ' is: ', num2str(result)]);

# # --- END OF FILE ---

# # Filename: calculate_sum.m
# function result = calculate_sum(x, y)
#     result = x + y;
# end

# # --- END OF FILE ---
# """
#     )
# )
