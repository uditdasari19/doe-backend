from typing import Set
import uuid
from agents.deep_web_search.classes.agent_state import AgentState
from agents.deep_web_search.classes.next_step import NextStep
from agents.deep_web_search.model_with_tools import model_with_tools_async
from agents.deep_web_search.utils.process_tool_response import process_tool_response
from langchain_core.prompts.chat import ChatPromptTemplate
from agents.prompts.instructions.deep_search_agent import PROMPT
from langchain_core.messages.ai import AIMessage

from langchain_core.runnables.config import RunnableConfig
from llm_config import get_llm


def fetch_unexplored_urls(sublinks_from_tool: Set[str], state: AgentState):
    return sublinks_from_tool - state["explored_urls"]


def return_immediately(state: AgentState):
    if state["current_total_links_explored"] >= state["max_links_that_can_be_explored"]:
        return True
    return False


async def call_model(state: AgentState, config: RunnableConfig):

    print("calling call_model")

    configurable = config.get("configurable", {})
    agent_loop_id = configurable.get("agent_loop_id", None)
    resource_usage_tracker_id = configurable.get("resource_usage_tracker_id", None)

    messages = state["messages"]
    # print("messages: ", messages)
    # Process tool response if any
    tool_response = await process_tool_response(messages, resource_usage_tracker_id)
    print("tool_response: ", tool_response)

    # Update state based on tool response
    if tool_response:
        if tool_response.type == "search":
            # For search type, add all sublinks at depth 1 (index 0)
            state["current_depth"] = 0

            # Initialize or extend sublinks_at_depth list if needed
            if not state["sublinks_at_depth"]:
                state["sublinks_at_depth"] = [set()]  # Index 0 for depth 1

            # Add sublinks to depth 1 (index 0)
            state["sublinks_at_depth"][0].update(set(tool_response.sublinks))

        elif tool_response.type == "explore":
            # Find the depth of the explored link
            explored_url = tool_response.url
            state["explored_urls"].add(explored_url)
            explored_depth = None
            exploration_summary = tool_response.exploration_summary
            if exploration_summary:
                state["explored_topics"].append(exploration_summary)

            for depth, links in enumerate(state["sublinks_at_depth"]):
                if explored_url in links:
                    explored_depth = depth + 1  # Convert 0-based index to 1-based depth
                    break

            if explored_depth is not None:
                state["current_depth"] = explored_depth
                state["max_depth_explored_till_now"] = max(
                    explored_depth, state["max_depth_explored_till_now"]
                )
                state["sublinks_at_depth"][explored_depth - 1].remove(explored_url)

                # Initialize or extend sublinks_at_depth list if needed
                next_depth_index = explored_depth
                if len(state["sublinks_at_depth"]) <= next_depth_index:
                    state["sublinks_at_depth"].extend(
                        [
                            set()
                            for _ in range(
                                next_depth_index + 1 - len(state["sublinks_at_depth"])
                            )
                        ]
                    )

                # Add new sublinks to the next depth level
                state["sublinks_at_depth"][next_depth_index].update(
                    fetch_unexplored_urls(set(tool_response.sublinks), state)
                )

                # Increment total links explored
                state["current_total_links_explored"] += 1

    # Format sublinks_at_depth into a string representation
    sublinks_representation = ""
    for depth, links in enumerate(state["sublinks_at_depth"]):
        sublinks_representation += f"Level {depth + 1}: {', '.join(links)}\n"
    print("State: ", state)
    return_immediately_response = AIMessage(
        content="I have completed exploring the maximum number of allowed links. Based on the exploration so far, I will now stop and summarize the findings.",
        tool_calls=[],
    )
    if return_immediately(state):
        response = return_immediately_response
    else:
        # Update prompt values based on current state
        prompt_values = {
            "user_query": state["user_query"],
            "current_depth": state["current_depth"],
            "max_depth_explored_till_now": state["max_depth_explored_till_now"],
            "sublinks_at_depth": sublinks_representation,  # Now passing the string representation
            "max_depth_that_can_be_explored": state["max_depth_that_can_be_explored"],
            "min_depth_that_should_be_explored": state[
                "min_depth_that_should_be_explored"
            ],
            "current_total_links_explored": state["current_total_links_explored"],
            "min_total_links": state["min_total_links"],
            "explored_topics_summaries": state.get("explored_topics", []),
            "past_steps_taken": await get_past_steps_taken(
                state["messages"], resource_usage_tracker_id
            ),
            "max_links_that_can_be_explored": state["max_links_that_can_be_explored"],
            "user_id": state["user_id"],
        }

        # Create the prompt template and format it
        prompt_template = ChatPromptTemplate.from_template(PROMPT)
        formatted_prompt = prompt_template.format(**prompt_values)
        llm = get_llm(resource_usage_tracker_id=resource_usage_tracker_id)
        next_step = await llm.with_structured_output(NextStep).ainvoke(
            [{"role": "user", "content": formatted_prompt}]
        )
        if next_step.stop_exploration:
            response = return_immediately_response
        else:
            model_with_tools = await model_with_tools_async(resource_usage_tracker_id)
            if next_step.exploration_type == "search":
                prompt = f"Search for the topic: {next_step.topic} and gather exploration links for the topic"
                response = model_with_tools.invoke(
                    [{"role": "user", "content": prompt}]
                )
            elif next_step.exploration_type == "explore":
                prompt = f"Explore the link: {next_step.url}"
                response = model_with_tools.invoke(
                    [{"role": "user", "content": prompt}]
                )
        # response = add_agent_loop_to_tool_call(response, state)

    return {
        "messages": [response],
        "user_query": state["user_query"],
        "current_depth": state["current_depth"],
        "max_depth_explored_till_now": state["max_depth_explored_till_now"],
        "sublinks_at_depth": state["sublinks_at_depth"],
        "max_depth_that_can_be_explored": state["max_depth_that_can_be_explored"],
        "min_depth_that_should_be_explored": state["min_depth_that_should_be_explored"],
        "current_total_links_explored": state["current_total_links_explored"],
        "min_total_links": state["min_total_links"],
        "agent_loop_id": agent_loop_id,
        "explored_urls": state.get("explored_urls", set()),
        "explored_topics": state.get("explored_topics", []),
        "max_links_that_can_be_explored": state["max_links_that_can_be_explored"],
        "user_id": state["user_id"],
    }


async def get_past_steps_taken(messages, resource_usage_tracker_id):
    """
    Create a narrative summary of all agent interactions.
    """
    summary_prompt = """Please provide a detailed chronological summary with not more than 1000 words of all agent interactions. Focus on:

1. The initial user query
2. Each major step the agent took, including:
   - What tools were called and why
   - Key information discovered from each tool response
   - How the agent used that information to make decisions
   - Any significant findings or insights gained

Format the summary as a clear narrative, for example:
"The user asked about [topic]. The agent began by [first action] which revealed [key findings]. 
This led to [next step], where the agent discovered [important information]. 
Through this exploration, the key findings included: [list major discoveries]..."

Important points:
- Maintain chronological order
- Focus on meaningful information and decisions
- Exclude technical details (tool IDs, metadata, response formats)
- Highlight the most important discoveries
- Show how each step connected to the next

Messages to summarize:
{messages}"""

    llm = get_llm(resource_usage_tracker_id=resource_usage_tracker_id)
    summary = await llm.ainvoke(
        [
            {
                "role": "user",
                "content": summary_prompt.format(messages=str(messages)),
            }
        ]
    )

    return "Exploration Summary: " + summary.content
