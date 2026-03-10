import json
import os
import time

# Lambda function name as defined in your template.yaml
lambda_function_name = "ChatWebsocketFunction"

os.environ["IS_TEST_RUN"] = "true"

# Perform a SAM build
print("Building the SAM application...")
os.system("sam build")
print("Build complete.\n")

# Read queries from input.txt
with open("batch_generate/input.txt", "r") as f:
    queries = f.readlines()

# Prepare the output file
output_file = "batch_generate/output.txt"
with open(output_file, "w") as out_f:
    for i, query in enumerate(queries):
        # Create an event object based on the query
        event = {
            "connectionId": "cmqhneVaIAMCJJQ=",
            "body": {
                "action": "receiveMessage",
                "message": query.strip(),
                "chat_bot_reply": "",  # You might want to modify this to include dynamic responses if necessary
            },
            "isTestRun": True,
        }

        # Generate a temporary event file
        event_file = f"temp_event_{i+1}.json"
        with open(event_file, "w") as temp_f:
            json.dump(event, temp_f, indent=4)

        # Run SAM local invoke command
        print(f"Running Lambda function with query {i+1}")
        result = os.popen(
            f"sam local invoke {lambda_function_name} -e {event_file}"
        ).read()

        # Write the query and the result to the output file
        out_f.write(f"Query {i+1}:\n{query.strip()}\n")
        out_f.write(f"Response:\n{result}\n")
        out_f.write("\n" + "-" * 50 + "\n")

        # Remove the temporary event file after execution
        os.remove(event_file)

        # Wait for 5 seconds before the next invocation
        print("Sleeping for 5 seconds...")
        time.sleep(5)

print("Execution complete. Check batch_generate/output.txt for the results.")
