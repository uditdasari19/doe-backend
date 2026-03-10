import json
import time
import subprocess
import os
import boto3
import uuid
import glob
import importlib.util
from utils.s3_utils import upload_code_to_s3, SupportedLanguage


VISUALIZATION_PATH = "/tmp/visualizations"


def execute_python(code, extra_libraries_to_be_installed):
    print("execute_python started")
    # No need to install libraries as they're pre-installed in the Docker image

    # Create temporary directory for visualizations
    viz_dir = VISUALIZATION_PATH
    os.makedirs(viz_dir, exist_ok=True)

    print("Parsing code for multiple files")
    files = parse_code(code)

    for filename, content in files.items():
        print(f"Writing {filename} to temporary file")
        with open(f"/tmp/{filename}", "w") as f:
            f.write(content)

    print("Installing extra libraries")
    if extra_libraries_to_be_installed:
        for library in extra_libraries_to_be_installed:
            try:
                if importlib.util.find_spec(library) is not None:
                    print(f"{library} already present, skipping installation")
                    continue

                print(f"Installing {library}")
                # Using EMF format for CloudWatch metrics
                print(
                    json.dumps(
                        {
                            "_aws": {
                                "Timestamp": int(time.time() * 1000),
                                "CloudWatchMetrics": [
                                    {
                                        "Namespace": "ExecuteCode/LibraryInstallations",
                                        "Dimensions": [["LibraryInstallation"]],
                                        "Metrics": [
                                            {
                                                "Name": "LibraryInstallationsDone",
                                                "Unit": "Count",
                                                "Value": 1,
                                            }
                                        ],
                                    }
                                ],
                            },
                            "LibraryInstallation": library,
                            "LibraryInstallationsDone": 1,
                        }
                    )
                )
                subprocess.check_call(
                    ["python3", "-m", "pip", "install", library, "--target", "/tmp"]
                )
            except subprocess.CalledProcessError as e:
                return {
                    "statusCode": 500,
                    "body": json.dumps(
                        {"error": f"Error installing {library}: {str(e)}"}
                    ),
                }

    print("Executing the code")
    # Execute the main.py file
    try:
        result = subprocess.run(
            ["python3", "/tmp/main.py"],
            capture_output=True,
            text=True,
            timeout=120,
        )

        # Only include stderr if the process failed
        error_output = result.stderr if result.returncode != 0 else ""

        s3_urls = upload_visualizations_to_s3(viz_dir)
        code_url = ""
        error = result.stderr
        
        if error_output == "":
            code_url = upload_code_to_s3(code, SupportedLanguage.PYTHON.value)

        return {
            "statusCode": 200,
            "body": json.dumps(
                {
                    "generated_code": code,
                    "output": result.stdout,
                    "error": error_output,
                    "visualizations": s3_urls,
                    "generated_code_url": code_url,
                }
            ),
        }
    except subprocess.TimeoutExpired:
        print("Python execution timed out")
        return {
            "statusCode": 408,
            "body": json.dumps({"error": "Execution timed out"}),
        }
    except Exception as e:
        print(f"Python execution failed with error: {str(e)}")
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
            for file in glob.glob(f"{viz_dir}/*"):
                os.remove(file)
            os.rmdir(viz_dir)


def parse_code(code):
    files = {}
    current_file = None
    current_content = []

    for line in code.split("\n"):
        if line.startswith("# Filename:"):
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


def upload_visualizations_to_s3(viz_dir):
    """Upload visualization files to S3 and return their URLs"""
    s3_client = boto3.client("s3")
    bucket_name = "visualizations-from-codegen"
    s3_urls = []

    # Upload all files in the visualization directory
    for file_path in glob.glob(f"{viz_dir}/*"):
        if os.path.isfile(file_path):
            file_name = os.path.basename(file_path)
            s3_key = f"python/{file_name}"

            try:
                s3_client.upload_file(file_path, bucket_name, s3_key)
                # Generate S3 URL
                url = f"https://{bucket_name}.s3.amazonaws.com/{s3_key}"
                s3_urls.append(url)
            except Exception as e:
                print(f"Failed to upload {file_name} to S3: {str(e)}")

    return s3_urls


# print(
#     execute_python(
#         """
# # Filename: main.py
# import numpy as np
# import matplotlib.pyplot as plt
# from wave_plotter import WavePlotter

# plotter = WavePlotter()
# plotter.create_plot()
# plotter.save_plot()

# # --- END OF FILE ---

# # Filename: wave_plotter.py
# import numpy as np
# import matplotlib.pyplot as plt
# print("wave_plotter.py loaded")

# class WavePlotter:
#     def __init__(self):
#         self.x = np.linspace(0, 2 * np.pi, 1000)
#         self.sin_y = np.sin(self.x)
#         self.cos_y = np.cos(self.x)

#     def create_plot(self):
#         plt.figure(figsize=(10, 6))
#         plt.plot(self.x, self.sin_y, 'b-', label='Sine')
#         plt.plot(self.x, self.cos_y, 'r-', label='Cosine')

#         plt.xlabel('x')
#         plt.ylabel('y')
#         plt.title('Sine and Cosine Waves')
#         plt.legend()
#         plt.grid(True)

#     def save_plot(self):
#         plt.savefig('/tmp/visualizations/wave_plot.png')
#         plt.close()

# # --- END OF FILE ---
# """
#     )
# )
