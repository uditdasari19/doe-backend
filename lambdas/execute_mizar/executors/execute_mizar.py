import os
import json
import subprocess

MIZAR_PATHS = [
    "/usr/local/bin/mizf",
    "/usr/bin/mizf",
]


def execute_mizar(code):
    MIZFILES = "/usr/local/share/mizar"
    os.environ['MIZFILES'] = MIZFILES

    files = parse_code(code)
    print("files", files)
    last_error = None

    for mizar_path in MIZAR_PATHS:
        try:
            for filename, content in files.items():
                with open(f"/tmp/{filename}", "w") as f:
                    f.write(content)

            main_file = next(
                (f for f in files.keys() if f.endswith(
                    ".miz")), next(iter(files.keys()))
            )

            cmd = [mizar_path, f"/tmp/{main_file}"]
            print(f"Trying command: {' '.join(cmd)}")

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60,
            )

            if result.returncode != 0:
                last_error = result.stderr or result.stdout
                continue

            return {
                "statusCode": 200,
                "body": json.dumps(
                    {
                        "output": result.stdout,
                        "error": "",
                    }
                ),
            }
        except FileNotFoundError:
            continue
        except Exception as e:
            last_error = str(e)
            continue
        finally:
            for filename in files.keys():
                if os.path.exists(f"/tmp/{filename}"):
                    os.remove(f"/tmp/{filename}")

    return {
        "statusCode": 500,
        "body": json.dumps({"error": last_error or "Could not find Mizar executable"}),
    }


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
#     execute_mizar(
#         """
# # Filename: main.miz
# environ
# begin

# theorem Th1: 1 = 1;
# proof
#   thus 1 = 1;
# end;

# note that 1 = 1;

# end;
# # --- END OF FILE ---
# """
#     )
# )
