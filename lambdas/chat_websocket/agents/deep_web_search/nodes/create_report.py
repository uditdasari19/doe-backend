from typing import List
import uuid
from agents.deep_web_search.classes.report_creation_state import ReportCreationState
from agents.deep_web_search.utils.process_tool_response import (
    process_report_creation_tool_response,
)
from langchain_core.prompts.chat import ChatPromptTemplate
from agents.prompts.instructions.report_creation import PROMPT
from langchain_core.messages.ai import AIMessage

from langchain_core.runnables.config import RunnableConfig
from llm_utils.gemini import GeminiPro1_5


async def augment_report_with_explored_topic(
    report: str, topic_content: str, user_query: str, resource_usage_tracker_id: str
):
    prompt = f"""You are a professional report writer. You need to integrate new information into an existing report about: {user_query}

    The report must follow this structured format with these specific sections:

    1. Introduction
    - Brief overview of the topic
    - Its significance 
    - Current context relevance
    - Keep it simple to not overwhelm the reader

    2. Current Developments
    - Latest advancements and breakthroughs
    - Recent studies, technology, and trends
    - Key contributions from companies, research groups, or thought leaders

    3. Foundational Concepts
    - Core principles and theories
    - Mathematical/logical foundations
    - Use accessible language while maintaining technical depth

    4. Potential Applications
    - Impact on various fields/industries
    - Specific examples and use cases
    - Transformative potential

    5. Limitations and Challenges
    - Current technical obstacles
    - Scalability issues
    - Theoretical barriers

    6. Conclusion
    - Forward-looking perspective
    - Summary of key insights
    - Future trajectory
    - Suggestions for addressing challenges

    Additional Requirements:
    - Use clear headings and subheadings
    - Maintain comprehensive coverage while ensuring readability
    - Provide specific examples and illustrative comparisons
    - Ensure professional and engaging tone
    - Do not include any citations or references in the report text

    Current Report:
    {report if report else "No existing report yet - please create initial report following the structure above."}

    New Information to Integrate:
    {topic_content}

    Please provide the complete updated report that:
    1. Follows the exact structure above
    2. Seamlessly integrates the new information into relevant sections
    3. Maintains consistent formatting and style
    4. Ensures all information directly relates to answering: {user_query}
    5. Keeps the report cohesive and avoids redundancy
    6. Preserves existing important information while adding new insights
    7. Does not include any citations or references in the report text

    Return the complete updated report with all sections."""

    response = await GeminiPro1_5(
        resource_usage_tracker_id=resource_usage_tracker_id
    ).ainvoke(prompt)
    return response.content


def get_citations(current_citations: List[str], tool_response: str) -> List[str]:
    # Find the citations section at the end of the response
    citations_start = tool_response.find("\n\nCitations: ")
    if citations_start == -1:
        return current_citations

    # Extract just the citations text after the prefix
    citations_text = tool_response[citations_start + len("\n\nCitations: ") :]

    # Split on commas and strip whitespace
    new_citations = [citation.strip() for citation in citations_text.split(",")]

    # Filter out any empty strings, "Unknown" citations, and deduplicate with current citations
    filtered_citations = [c for c in new_citations if c and c != "Unknown"]

    # Combine current and new citations, removing duplicates while preserving order
    all_citations = current_citations.copy()
    for citation in filtered_citations:
        if citation not in all_citations:
            all_citations.append(citation)

    return all_citations


def return_immediately(state: ReportCreationState):
    if state["more_topics_that_can_be_explored"] <= 0:
        return True
    return False


async def create_report(state: ReportCreationState, config: RunnableConfig):
    configurable = config.get("configurable", {})
    agent_loop_id = configurable.get("agent_loop_id", None)
    resource_usage_tracker_id = configurable.get("resource_usage_tracker_id", None)
    messages = state["messages"]
    # Process tool response if any
    report_creation_tool_response = process_report_creation_tool_response(messages)

    if report_creation_tool_response:
        explored_topic = report_creation_tool_response.explored_topic
        content = report_creation_tool_response.content
        state["explored_topics"].append(explored_topic)
        state["citations"] = get_citations(state["citations"], content)
        state["more_topics_that_can_be_explored"] -= 1
        # state["report"] = augment_report_with_explored_topic(
        #     state["report"], content, state["user_query"], state["resource_usage_tracker_id"]
        # )
        state["raw_report_info"] += (
            "\n\n explored topic: " + explored_topic + "\n" + content
        )
    return_immediately_response = AIMessage(
        content="I have completed my exploration.",
        tool_calls=[],
    )
    if return_immediately(state):
        response = return_immediately_response
    else:
        # Update prompt values based on current state
        prompt_values = {
            "user_query": state["user_query"],
            "explored_topics": state["explored_topics"],
            "topics_to_be_explored": state["topics_to_be_explored"],
        }

        # Create the prompt template and format it
        prompt_template = ChatPromptTemplate.from_template(PROMPT)
        formatted_prompt = prompt_template.format(**prompt_values)
        report_creation_model_with_tools = await report_creation_model_with_tools(
            resource_usage_tracker_id
        )
        # Call the model with the formatted prompt
        response = report_creation_model_with_tools.invoke(
            [{"role": "user", "content": formatted_prompt}]
        )
        return response
        # response = add_agent_loop_to_tool_call(response, state)

    return {
        "messages": [response],
        "explored_topics": state.get("explored_topics", []),
        "topics_to_be_explored": state.get("topics_to_be_explored", []),
        "report": state.get("report", ""),
        "user_query": state.get("user_query", ""),
        "user_id": state.get("user_id", ""),
        "citations": state.get("citations", []),
        "more_topics_that_can_be_explored": state.get(
            "more_topics_that_can_be_explored", 40
        ),
        "raw_report_info": state.get("raw_report_info", ""),
    }
