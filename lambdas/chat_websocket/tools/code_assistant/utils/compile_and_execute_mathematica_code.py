from wolframclient.evaluation import WolframCloudSession
from wolframclient.language import wl, wlexpr
from wolframclient.evaluation import SecuredAuthenticationKey
from dotenv import load_dotenv
import os
import uuid
import boto3
from s3_utils import upload_code_to_s3, upload_blob_to_s3, SupportedLanguage


# Load environment variables (Wolfram Cloud credentials)
load_dotenv()

s3_client = boto3.client('s3')
bucket_name = "visualizations-from-codegen"
folder_name = "mathematica/"

class WolframCloudClient:
    def __init__(self, consumer_key, consumer_secret):
        self.credentials = SecuredAuthenticationKey(
            consumer_key=consumer_key,
            consumer_secret=consumer_secret
        )
        self.session = None

    def connect(self):
        try:
            self.session = WolframCloudSession(credentials=self.credentials)
            self.session.start()
            return True
        except Exception as e:
            print(f"Failed to connect to Wolfram Cloud: {str(e)}")
            return False

    def disconnect(self):
        if self.session:
            self.session.stop()
            self.session = None

    def evaluate(self, code):
        if not self.session:
            raise RuntimeError("Not connected to Wolfram Cloud")

        try:
            # Use evaluate_wrap to handle the response more easily
            result = self.session.evaluate_wrap(code)
            if hasattr(result, 'result'):
                return result
            return result

        except Exception as e:
            print(f"Evaluation failed: {str(e)}")
            return None

# # Function to save the result as a file (in the current working directory)
# def save_to_temp_directory(binary_data, file_name, format):
#     try:
#         # Get the current working directory
#         current_directory = os.getcwd()

#         # Generate the full path for the file in the current directory
#         temp_file_path = os.path.join(current_directory, f"{file_name}.{format}")

#         # Write the binary data to the file
#         with open(temp_file_path, 'wb') as file:
#             file.write(binary_data)

#         print(f"File saved as: {temp_file_path}")
#         return temp_file_path
#     except Exception as e:
#         print(f"Failed to save the plot as {format}: {str(e)}")
#         return None
    
# Function to upload the result as a file to S3 and return the public URL


# Conversion functions for different formats
def convert_to_mp4(client, result, file_name):
    """Convert Mathematica result (Manipulate) to MP4 format."""
    try:
        mp4_data = client.evaluate(wl.ExportByteArray(result, 'MP4')).result
        file_name = f"{file_name}.mp4"
        visualization_url = upload_blob_to_s3(mp4_data, bucket_name=bucket_name, folder_name=folder_name, file_name=file_name)
        return {"status": "success", "visualization_url": visualization_url}
    except Exception as e:
        return {"status": "error", "error": f"Failed to convert result to MP4: {str(e)}"}

def convert_to_svg(client, result, file_name):
    """Convert Mathematica result (Graphics3D) to SVG format."""
    try:
        svg_data = client.evaluate(wl.ExportByteArray(result, 'SVG')).result
        file_name=f"{file_name}.svg"
        visualization_url = upload_blob_to_s3(svg_data, bucket_name=bucket_name, folder_name=folder_name, file_name=file_name)
        return {"status": "success", "visualization_url": visualization_url}
    except Exception as e:
        return {"status": "error", "error": f"Failed to convert result to SVG: {str(e)}"}

def convert_to_png(client, result, file_name):
    """Convert Mathematica result (Graphics) to PNG format."""
    try:
        png_data = client.evaluate(wl.ExportByteArray(result, 'PNG')).result
        file_name=f"{file_name}.svg"
        visualization_url = upload_blob_to_s3(png_data, bucket_name=bucket_name, folder_name=folder_name, file_name=file_name)
        return {"status": "success", "visualization_url": visualization_url}
    except Exception as e:
        return {"status": "error", "error": f"Failed to convert result to PNG: {str(e)}"}


# Execute Mathematica code and return the result
def compile_and_execute_mathematica_code(code):
    consumer_key = os.getenv("WOLFRAM_CONSUMER_KEY")
    consumer_secret = os.getenv("WOLFRAM_SECRET_KEY")

    client = WolframCloudClient(consumer_key, consumer_secret)

    result_status = {"status": "error", "error": ""}

    try:
        # Attempt connection to Wolfram Cloud
        if client.connect():
            try:
                # Convert code to Mathematica expression
                code_expr = wlexpr(code)
                evaluation_result = client.evaluate(code_expr)

                if evaluation_result is None:
                    raise Exception("Failed to evaluate the Mathematica code.")

                result_dict = evaluation_result.__dict__

                if result_dict.get('_success'):
                    result = result_dict.get('parsed_response', {}).get('Result')
                    file_name = str(uuid.uuid4())  # Generate unique filename

                    # Handle different result types
                    if "Manipulate" in str(result):
                        visualization_result = convert_to_mp4(client, result, file_name)
                    elif "Graphics3D" in str(result):
                        visualization_result = convert_to_svg(client, result, file_name)
                    elif "Graphics" in str(result) or "Graph" in str(result):
                        visualization_result = convert_to_png(client, result, file_name)
                    else:
                        visualization_result = {"status": "error", "error": "Unsupported result type"}

                    # If there's an error in the conversion process
                    if visualization_result.get("status") == "error":
                        result_status["error"] = visualization_result.get("error")
                        result_status["status"] = "error"
                        return result_status

                    # If conversion was successful, update result with the visualization URL
                    visualization_url = visualization_result.get('visualization_url')
                    generated_code_url = upload_code_to_s3(code, SupportedLanguage.MATHEMATICA.value, file_name)

                    result_status.update({
                        "status": "success",
                        "result": result_dict.get('parsed_response').get("OutputLog"),
                        "visualizations": visualization_url,
                        "generated_code_url": generated_code_url
                    })
                else:
                    error_details = {
                        "failure_type": result_dict.get('_failure'),
                        "messages": result_dict.get('_messages'),
                        "parsed_messages": result_dict.get('parsed_response', {}).get('MessagesText'),
                        "result": result_dict.get('_result')
                    }
                    result_status["error"] = f"Evaluation failed. Failure details: {error_details}"

            except Exception as e:
                result_status["error"] = f"An error occurred during evaluation: {str(e)}"
            finally:
                client.disconnect()

        else:
            result_status["error"] = "Failed to connect to Wolfram Cloud"

    except Exception as e:
        result_status["error"] = f"Exception occurred: {str(e)}"

    return result_status



   
# if __name__ == "__main__":
#     main()

code_1 = '''
(*
  Mathematica Code to Solve the System of Equations:
    x + y = 4
    x - y = -2
*)

(* Define the system of equations *)
equations = {
  x + y == 4,
  x - y == -2
};

(* Define the variables to solve for *)
variables = {x, y};

(* Solve the equations *)
solution = Solve[equations, variables];

(* Check if a solution exists *)
If[solution === {},
  Print["No solution found for the given system of equations."],

  (* Extract and display the solutions *)
  {xSolution, ySolution} = {x, y} /. First[solution];
  Print["Solution:"];
  Print["x = ", xSolution];
  Print["y = ", ySolution];

  (* Expected Output:
     Solution:
     x = 1
     y = 3
  *)
]

(*
  Test Case:
  Running the above code should output:
    Solution:
    x = 1
    y = 3
*)
'''

code_2_failure = '''
(* Function to plot the line x + y = 7 *)
PlotLineXPlusYEquals7[] := Module[
  {equation, plotRange},

  (* Define the implicit equation x + y = 7 *)
  equation = x + y == 7;

  (* Set a reasonable plot range *)
  plotRange = {{x, 0, 10}, {y, 0, 10}};

  (* Create the contour plot for the equation *)
  ContourPlot[
    equation,
    Evaluate[Sequence @@ plotRange],             (* Pass the ranges correctly *)
    ContourStyle -> Thick,                       (* Make the line thick for clarity *)
    AxesLabel -> {"x", "y"},                     (* Label the axes *)
    PlotLabel -> "Plot of the Line x + y = 7",   (* Add a title to the plot *)
    GridLines -> Automatic,                      (* Add grid lines for better readability *)
    Frame -> True,                               (* Add a frame around the plot *)
    BaseStyle -> {FontSize -> 14}                (* Set a larger font size for readability *)
  ]
]

(* Test case: Generate and display the plot *)
PlotLineXPlusYEquals7[]


'''

code_2_success = '''
(* Mathematica code to plot the line x + y = 7 in a 2D coordinate system *)

plot = ContourPlot[
  x + y == 7,
  {x, 0, 10}, {y, 0, 10},
  ContourStyle -> Thick,                        (* Make the line thick for clarity *)
  AxesLabel -> {"x", "y"},                      (* Label the axes *)
  PlotLabel -> "Plot of the Line x + y = 7",    (* Add a title to the plot *)
  GridLines -> Automatic,                       (* Add grid lines for better readability *)
  Frame -> True,                                (* Add a frame around the plot *)
  BaseStyle -> {FontSize -> 14}                 (* Set a larger font size for readability *)
]
'''

code_3 = """
(* Create a 3D sphere with smooth shading and proper lighting *)
sphereGraphics = Graphics3D[
  {
    Specularity[White, 30],        (* Add specular highlights for shininess *)
    Directive[
      Blue,                        (* Set the color of the sphere *)
      Specularity[White, 20]       (* Enhance specular reflection *)
    ],
    Sphere[]                        (* Define the sphere at the origin with default radius *)
  },
  Lighting -> "Neutral",            (* Use neutral lighting for balanced shading *)
  Boxed -> False,                   (* Remove the bounding box for a cleaner look *)
  Background -> White,              (* Set a white background *)
  SphericalRegion -> True,          (* Ensure the sphere remains centered and scaled *)
  ImageSize -> 300                   (* Set the size of the rendered image *)
]
"""

code_4 = """
DensityPlot[
  Sin[x]*Cos[y],
  {x, 0, 10}, {y, 0, 10},

  ColorFunction -> "Temperature", (* Use a temperature color scheme *)
  PlotPoints -> 50,               (* Increase initial sample points for higher resolution *)
  MaxRecursion -> 4,              (* Allow more recursive sampling for detail *)

  PlotLegends -> BarLegend[{"Temperature", {-1, 1}}], (* Add a legend with temperature range *)

  PlotLabel -> Style["Heatmap of f(x,y) = sin(x)cos(y)", 14, Bold], (* Add a styled plot label *)
  FrameLabel -> {Style["x", 12], Style["y", 12]},                  (* Label axes *)
  PlotRange -> All                                                  (* Include all function values *)
]
"""

code_5 = """
Graph[{1 -> 2, 2 -> 3, 3 -> 4, 4 -> 1, 1 -> 3},
  VertexStyle -> Blue,
  EdgeStyle -> Red,
  VertexSize -> Medium,
  VertexLabels -> "Name",
  EdgeLabels -> None,
  GraphLayout -> "SpringEmbedding"
]
"""
code_6 = '''
            Animate[
                Plot3D[Sin[Sqrt[x^2 + y^2] - t], {x, -10, 10}, {y, -10, 10}, 
                    PlotRange -> {-1, 1}, 
                    AxesLabel -> {"x", "y", "z"}, 
                    ColorFunction -> "Rainbow", 
                    Lighting -> "Neutral"], 
                {t, 0, 20}
            ]
            '''
code_7 = '''
Manipulate[
  ParametricPlot3D[
    Evaluate[
      {x[t], y[t], z[t]} /.
        NDSolve[
          {
            x'[t] == sigma (y[t] - x[t]),
            y'[t] == x[t] (rho - z[t]) - y[t],
            z'[t] == x[t] y[t] - beta z[t],
            x[0] == 0, y[0] == 1, z[0] == 1.05
          },
          {x, y, z},
          {t, 0, 50}
        ]
    ],
    {t, 0, 50},
    PlotStyle -> {Thick, Blue},
    AxesLabel -> {"x", "y", "z"},
    Boxed -> True,
    PlotRange -> All,
    ViewPoint -> {1.3, -2.4, 2}
  ],
  {{sigma, 10, "sigma"}, 0, 20},
  {{rho, 28, "rho"}, 0, 50},
  {{beta, 8/3, "beta"}, 0, 8}
]

'''

# response = compile_and_execute_mathematica_code(code_7)
# print (response)
# # print(response.get("status"))
# # print(response.get("result"))

# # print(type(response))

# print(response)