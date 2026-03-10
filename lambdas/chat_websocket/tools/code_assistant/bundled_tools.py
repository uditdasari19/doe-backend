from tools.code_assistant.tools.generate_and_execute_c_code_tool import (
    generate_and_execute_c_code_tool,
)
from tools.code_assistant.tools.generate_and_execute_java_code_tool import (
    generate_and_execute_java_code_tool,
)
from tools.code_assistant.tools.generate_and_execute_python_code_tool import (
    generate_and_execute_python_code_tool,
)

from tools.code_assistant.tools.generate_and_execute_website_code_tool import (
    generate_and_execute_website_code_tool,
)

from tools.code_assistant.tools.generate_and_execute_lean_code_tool import (
    generate_and_execute_lean_code_tool,generate_and_execute_lean_code_to_prove_solution_tool
)

from tools.code_assistant.tools.generate_and_execute_coq_code_tool import (
    generate_and_execute_coq_code_tool,
)
from tools.code_assistant.tools.generate_and_execute_markdown_code_tool import (
    generate_and_execute_markdown_code_tool,
)
from tools.code_assistant.tools.generate_and_execute_mermaid_code_tool import (
    generate_and_execute_mermaid_code_tool,
)

from tools.code_assistant.tools.generate_and_execute_sql_code_tool import (
    generate_and_execute_sql_code_tool,
)
from tools.code_assistant.tools.generate_and_execute_mathematica_code_tool import (
    generate_and_execute_mathematica_code_tool,
)

from dynamic_tool_wrapper.dynamic_tool_wrapper import (
    DynamicToolWrapper,
)

TOOLS = [
    DynamicToolWrapper(tool=tool)  # Directly pass the tool instance
    for tool in  [
        generate_and_execute_c_code_tool,
        generate_and_execute_java_code_tool,
        generate_and_execute_python_code_tool,
        generate_and_execute_website_code_tool,
        generate_and_execute_lean_code_tool,
        generate_and_execute_lean_code_to_prove_solution_tool,
        generate_and_execute_coq_code_tool,
        generate_and_execute_markdown_code_tool,
        generate_and_execute_mermaid_code_tool,
        generate_and_execute_sql_code_tool,
        generate_and_execute_mathematica_code_tool
    ]
]

