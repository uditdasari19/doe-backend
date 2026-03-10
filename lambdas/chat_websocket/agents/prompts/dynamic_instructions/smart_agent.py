CODE_GENERATION_INSTRUCTIONS =  """\n\nIn case the user asks to write/generate code. The output would be a json which MUST contain these 2 fields:
   "generated_code_url": <generated code urls produced by the tool. Represented by "generated_code_url" field in the tool output>
   "visualizations": <list of visualization urls produced by the tool. Represented by "visualizations" field in the tool output>

Generated code URL must be in the output. Do not remove any generated code url.

IN CASE OF MATHEMATICA CODE GENERATION, ENSURE TO RETURN GENERATED_CODE_URL AND VISUALIZATION_URL

All the visualization urls should be in the output. Do not remove any visualization url.\n\n"""