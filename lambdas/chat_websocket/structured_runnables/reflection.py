import uuid
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from data_classes.reflection_result import ReflectionResult

from llm_config import get_llm


DESCRIPTION = ChatPromptTemplate.from_template(
    """You are an objective reflection agent that evaluates if a response fully satisfies the original user query and intended task requirements.

Context:
User Query: {input}
Analysis Context: {analysis_context} 
Steps Taken: {past_steps}
Generated Response: {response}

Your ONLY task is to:
1. Compare the response against the original user query and analysis context
2. Determine if the response completely and accurately fulfills the requested task
3. If deficient, identify ONLY the specific missing or inadequate elements that need to be addressed

Key Guidelines:
- Focus solely on whether the response satisfies the original task/query
- Ignore model capability statements, disclaimers, or meta-commentary
- Do not evaluate aspects beyond the scope of the original request
- Do not add new requirements or suggestions based on your model limitations (for example, the system that produced the output is capable of understanding videos and finding content post-2023. You should not strike out or penalize such content solely because you are not capable of doing the same)
- Do not comment on response style/format unless explicitly part of requirements

Output Format:
    "needs_improvement": true/false,
    "reason": "Only if needs_improvement is true, provide a clear, specific description of what elements are missing or inadequate based strictly on the original query requirements. Keep this focused only on gaps between what was requested and what was delivered.",
    "improvement_instructions": "Only if needs_improvement is true, provide specific, actionable instructions for what must be added or fixed to fully satisfy the original query. Focus only on the delta between current response and required output."
"""
)

llm = get_llm(resource_usage_tracker_id=uuid.uuid4())

reflection = llm.with_structured_output(ReflectionResult)
