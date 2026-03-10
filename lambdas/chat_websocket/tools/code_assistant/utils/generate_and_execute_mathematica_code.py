import textwrap
from llm_config import get_llm, ModelName
from tools.code_assistant.utils.compile_and_execute_code import (
    compile_and_execute_code,
    retry_code_generation,
)

def generate_mathematica_code(
    query: str,
    llm,
    last_error: str = None,
    previous_code: str = None,
    helpful_documentation: str = None,
) -> dict:
    """Generate Mathematica code using the LLM"""
    error_context = ""
    if last_error:
        error_context += f"\nPrevious error: {last_error}"
    if previous_code:
        error_context += f"\nPrevious code attempt:\n{previous_code}"

    prompt = f"""
You are an expert assistant specializing in Mathematica. Write efficient and idiomatic Mathematica code based on the following query. If there is a previous error mentioned, make sure your new code addresses and fixes that issue.
Query:
{query}

Previous Error (if any):
{error_context}

Helpful Documentation:
Refer to this documentation link for additional information and best practices: {helpful_documentation}

Instructions:
Generate Mathematica code to accomplish the given task in a single, self-contained block. Follow these guidelines:

1. **Do not define functions or use `Module` or `Block` for scoping.**
2. **Do not assign output to variables** unless absolutely necessary. 
   - For example, if the task requires generating a plot or visualization, return the plot directly without assigning it to a variable. 
   - Avoid code like this:
     ```mathematica
     plot = ContourPlot[
       x + y == 7,
       {{x, 0, 10}}, {{y, 0, 10}},
       ContourStyle => Thick,
       AxesLabel => {{"x", "y"}},
       PlotLabel => "Plot of the Line x + y = 7"
     ]
     plot
     ```
   - Instead, return the plot directly:
     ```mathematica
     ContourPlot[
       x + y == 7,
       {{x, 0, 10}}, {{y, 0, 10}},
       ContourStyle => Thick,
       AxesLabel => {{"x", "y"}},
       PlotLabel => "Plot of the Line x + y = 7"
     ]
     ```
3. Keep the flow of execution linear and straightforward, avoiding abstraction.
4. Use standard Mathematica expressions that produce visible results directly.
5. Make the code ready-to-run: it should not require extra steps to execute.
6. Base the structure and style of the code on examples from the Wolfram documentation.
7. Ensure the code is formatted for clarity, with inline comments for explanation.
8. **Never use `Export`** for visualizations or images; this should be handled externally. DO NOT USE Export even if input says so.
9. Consider working and non-working code examples for error-ridden codes.
10. When generating animations, try to keep them a little long lasting (ATLEAST A MINUTE with reasonable paramaters change frame rate to understand what is happening).

SPECIAL SYNTAX WARNINGS:
- No markdown code block delimiters
- No external comment styles
- Write PURE Mathematica code for direct execution
- Avoid syntax that triggers Wolfram Cloud evaluation errors
- Don't start the code with word Mathematica

### Task
Now, generate Mathematica code to accomplish the following: {query}. 

Output:
- Return only the complete Mathematica code block.
- Ensure the code is formatted for easy readability.
- If the task involves mathematical constants or parameters such as sigma (σ), rho (ρ), or beta (β), **ensure you use their ASCII equivalents (sigma, rho, beta)** to avoid potential encoding issues.
"""


    try:
        # print("prompt: ", prompt)
        # response = llm.invoke(prompt)
        response = llm.invoke(prompt)
        # print("response: ", response)
        code = preprocess_code(response.content.strip())
        # print("code: ", code)
        executor_response = compile_and_execute_code(code, "mathematica")

        
        if executor_response.get("status") == "success":
           return {
                "generated_code": code,
                "output": executor_response.get("result", ""),
                "error": None,
                "visualizations": executor_response.get("visualizations", []),
                "generated_code_url": executor_response.get("generated_code_url", "")
            }

        

        return {"error": executor_response.get("error"), "generated_code": code}

    except Exception as e:
        return {"error": str(e), "generated_code": code if "code" in locals() else None}


code_example_prompt = """
### Example: Working Code
(* Mathematica code to plot the line x + y = 7 in a 2D coordinate system *)

plot = ContourPlot[
  x + y == 7,
  x, 0, 10, y, 0, 10,
  ContourStyle -> Thick,                        (* Make the line thick for clarity *)
  AxesLabel -> "x", "y",                    (* Label the axes *)
  PlotLabel -> "Plot of the Line x + y = 7",    (* Add a title to the plot *)
  GridLines -> Automatic,                       (* Add grid lines for better readability *)
  Frame -> True,                                (* Add a frame around the plot *)
  BaseStyle -> FontSize -> 14                (* Set a larger font size for readability *)
]

Example: Non-Working Code
(* Mathematica code to plot the line x + y = 7 in a 2D coordinate system *)

plot = ContourPlot[
  x + y == 7,
  x, 0, 10, y, 0, 10,
  ContourStyle -> Thick,                        (* Make the line thick for clarity *)
  AxesLabel -> "x", "y",                    (* Label the axes *)
  PlotLabel -> "Plot of the Line x + y = 7",    (* Add a title to the plot *)
  GridLines -> Automatic,                       (* Add grid lines for better readability *)
  Frame -> True,                                (* Add a frame around the plot *)
  BaseStyle -> FontSize -> 14                (* Set a larger font size for readability *)
]
plot
This results in recursion limit error with wolfram client. Something like  'Recursion depth of 1024 exceeded'

### Example: Non-Working Code
(* The following is a modularized design and should be avoided *)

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


Sphere example

working code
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


Non-working code (Never Use Export)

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

(* Export the 3D sphere as an SVG file *)
Export["SmoothSphere.svg", sphereGraphics]

"""

def preprocess_code(response):
    return textwrap.dedent(response)


def generate_and_execute_mathematica_code(
    query: str, helpful_documentation: str = None
) -> dict:
    """
    Generate Mathematica code based on the given query using an LLM.

    Args:
        query (str): The query describing the desired Mathematica code.

    Returns:
        dict: Dictionary containing generated code, execution output and any errors
    """
    llm = get_llm(model=ModelName.OPENAI_MINI_LATEST)

    return retry_code_generation(
        query=query,
        generator_func=generate_mathematica_code,
        max_retries=10,
        llm=llm,
        helpful_documentation=helpful_documentation,
    )