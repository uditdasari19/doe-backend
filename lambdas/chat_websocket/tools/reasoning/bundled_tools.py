from tools.reasoning.tools.answer_simple_reasoning_question import (
    answer_simple_reasoning_question,
)
from tools.reasoning.tools.answer_complex_reasoning_question import (
    answer_complex_reasoning_question,
)

from dynamic_tool_wrapper.dynamic_tool_wrapper import (
    DynamicToolWrapper,
)

TOOLS = [
    DynamicToolWrapper(tool=tool)  # Directly pass the tool instance
    for tool in  [
        answer_simple_reasoning_question,
        answer_complex_reasoning_question,
    ]
]

