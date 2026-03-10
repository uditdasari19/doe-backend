import json
import uuid
import os
import asyncio

from agents.deep_web_search.graphs.exploration_graph import exploration_graph
from agents.deep_web_search.graphs.report_creation_graph import report_creation_graph
from agents.deep_web_search.utils.create_final_report import create_final_report
from globals.utils import ResourceUsageTracker
from langchain_core.messages.human import HumanMessage


AGENT_NAME = "DeepSearchAgent"
SEARCH_OPERATION = "search"


async def run_agent(input_message, user_id):
    agent_loop_id = str(uuid.uuid4())  # Convert UUID to string for better compatibility
    resource_usage_tracker = await ResourceUsageTracker.create(
        usage_name="Deep Web Search agent token usage",
        usage_description="Token usage related to deep web search agent",
    )

    # Create initial message
    initial_message = HumanMessage(content=input_message)

    # Initialize state with all required fields
    initial_state = {
        "messages": [initial_message],  # Initialize messages list with the user's input
        "user_query": input_message,
        "current_depth": 0,
        "max_depth_explored_till_now": 0,
        "sublinks_at_depth": [set()],
        "max_depth_that_can_be_explored": 20,
        "min_depth_that_should_be_explored": 10,
        "current_total_links_explored": 0,
        "min_total_links": 15,
        "explored_urls": set(),
        "explored_topics": [],
        "max_links_that_can_be_explored": 30,
        "user_id": user_id,
    }
    exploration_config = {
        "recursion_limit": 1000,
        "resource_usage_tracker_id": resource_usage_tracker.id,
        "agent_loop_id": agent_loop_id,
    }
    event = None

    latest_state = initial_state
    # Run the workflow using astream instead of stream
    async for event in exploration_graph.astream(
        initial_state,
        exploration_config,
    ):
        for node, result in event.items():
            print("Calling node: " + str(node) + "\n")
            latest_state = result
    # Create report
    report_creation_state = {
        "messages": [
            HumanMessage(content="Create a report about the topics explored so far.")
        ],
        "user_query": input_message,
        "topics_to_be_explored": latest_state["explored_topics"],
        "explored_topics": [],
        "report": "",
        "user_id": user_id,
        "no_of_more_topics_that_can_be_explored": 40,
        "citations": [],
        "raw_report_info": "",
    }
    report_creation_config = {
        "recursion_limit": 1000,
        "resource_usage_tracker_id": resource_usage_tracker.id,
        "agent_loop_id": agent_loop_id,
    }
    final_report = ""
    raw_report_info = ""
    report_with_single_call = ""
    citations = []

    # Use astream for report creation as well
    async for event in report_creation_graph.astream(
        report_creation_state,
        report_creation_config,
    ):
        for node, result in event.items():
            print("Calling node: " + str(node) + "\n", "result: ", result)
            if "report" in result:
                final_report = result["report"]
                citations = result["citations"]
                raw_report_info = result["raw_report_info"]
    print("final_report: ", final_report)
    print("citations: ", citations)
    report_with_single_call = create_final_report(
        raw_report_info, input_message, resource_usage_tracker.id
    )
    print("report_with_single_call: ", report_with_single_call)

    # Save the final report to a file
    report_dir = "reports"
    if not os.path.exists(report_dir):
        os.makedirs(report_dir)

    report_filename = f"{report_dir}/report_{agent_loop_id}.txt"
    with open(report_filename, "w") as f:
        f.write(final_report + "\n\nCitations: " + ", ".join(citations))

    return final_report + "\n\nCitations: " + ", ".join(citations)


# Example usage
if __name__ == "__main__":
    user_input = "What have we learned about exoplanets in the habitable zone, and what are the most promising candidates for potential life?"
    response_messages = asyncio.run(run_agent(user_input, "uditdasari"))
    print(response_messages)

    # Create report
    # report_creation_state = {
    #     "messages": [
    #         {
    #             "role": "user",
    #             "content": "Create a report about the topics explored so far.",
    #         }
    #     ],
    #     "user_query": "What is the current state of brain-computer interface technology and its potential implications for healthcare, ethics, and human enhancement?",
    #     "explored_topics": [],
    #     "topics_to_be_explored": [
    #         "What are the latest technological advancements and current state of brain-computer interface technology, including recent developments like Neuralink?",
    #         "What are the main ethical concerns and challenges surrounding brain-computer interfaces, including privacy, security, and human enhancement?",
    #         "What are the specific healthcare applications and medical benefits of brain-computer interfaces, including current clinical trials and medical treatments?",
    #         "Find information about recent technological developments, market growth, and commercial applications of brain-computer interfaces",
    #         "Find information about recent technological developments in BCIs, including Neuralink's first human implant and clinical applications",
    #         "Find information about recent technological developments in BCIs, including clinical applications and non-invasive methods",
    #         "Find information about invasive brain-computer interfaces, their potential benefits, risks, and ethical considerations",
    #         "Find information about recent technological developments in BCIs, including clinical applications and non-invasive methods, particularly focusing on new research and breakthroughs",
    #         "Find information about recent developments in invasive brain-computer interfaces, their benefits, risks, and ethical implications",
    #         "Find information about recent developments in invasive brain-computer interfaces, including Neuralink's first human implant, benefits, risks, and ethical implications",
    #         "Find information about recent developments in non-invasive brain-computer interface technologies, particularly focusing on new research methods and clinical applications",
    #         "Find information about recent developments in invasive brain-computer interfaces, their benefits, risks, and ethical implications, including regulatory considerations",
    #         "Find information about non-invasive brain-computer interface technologies, particularly focusing on recent breakthroughs like holographic imaging and clinical applications",
    #         "Find information about ethical challenges and governance considerations for brain-computer interfaces, including privacy, safety, and regulatory frameworks",
    #         "Find information about the latest developments in invasive brain-computer interfaces, their benefits, risks, and ethical implications, including recent clinical trials and regulatory considerations",
    #         "Find information about holographic imaging and non-invasive methods for recording neural activity in brain-computer interfaces",
    #         "Find information about clinical applications, regulatory frameworks, and governance considerations for brain-computer interfaces, including recent trials and safety protocols",
    #         "Find information about the latest developments in invasive brain-computer interfaces, their benefits, risks, and ethical implications, including recent clinical trials and regulatory frameworks",
    #         "Find information about the latest developments in invasive brain-computer interfaces, their benefits, risks, and ethical implications, including recent clinical trials and regulatory frameworks",
    #         "Find information about the latest developments in invasive brain-computer interfaces, their benefits, risks, and ethical implications, including recent clinical trials and regulatory frameworks",
    #         "Find information about recent developments in non-invasive brain-computer interface technologies, particularly focusing on holographic imaging and optical recording methods",
    #         "Find information about UT Austin Dell Medical School's research on BCIs, including their work with neurological conditions and VR applications",
    #         "Find information about the latest developments in invasive brain-computer interfaces, their benefits, risks, and ethical implications, including recent clinical trials and regulatory frameworks",
    #         "Find information about BCI market growth projections, market size, and future forecasts",
    #         "Find information about the latest developments in invasive brain-computer interfaces, their benefits, risks, and ethical implications, including recent clinical trials",
    #         "Find information about the latest developments in invasive brain-computer interfaces, their benefits, risks, and ethical implications, including recent clinical trials and regulatory frameworks",
    #         "Find information about holographic imaging and non-invasive methods for recording neural activity in brain-computer interfaces, particularly the Johns Hopkins research",
    #         "Find information about the latest developments in invasive brain-computer interfaces, their benefits, risks, and ethical implications, including recent clinical trials and regulatory frameworks",
    #         "Find information about Neuralink's first human BCI implant and initial results from the PRIME clinical trial",
    #         "Find information about holographic imaging and non-invasive methods for recording neural activity, particularly the Johns Hopkins research and recent breakthroughs",
    #         "Find information about the latest developments in invasive brain-computer interfaces, their benefits, risks, and ethical implications",
    #         "Find information about the Johns Hopkins holographic imaging breakthrough for non-invasive neural activity recording and its implications for BCI technology",
    #         "Find information about the latest developments in invasive brain-computer interfaces, their benefits, risks, and ethical implications, focusing on transformative potential and regulatory considerations",
    #         "Find information about the Johns Hopkins holographic imaging breakthrough and non-invasive methods for neural activity recording",
    #         "Find information about the Johns Hopkins holographic imaging breakthrough and non-invasive methods for neural activity recording",
    #         "Find information about the Johns Hopkins holographic imaging breakthrough and non-invasive methods for neural activity recording",
    #         "Find information about the Johns Hopkins holographic imaging breakthrough for non-invasive neural activity recording and its implications for BCI technology",
    #         "Find information about BCI market growth projections, market size, future forecasts, and market analysis from IDTechEx and other sources",
    #         "Find information about the novel non-invasive holographic imaging method for recording neural activity, including technical details and potential implications for BCI technology",
    #         "Find information about the Johns Hopkins holographic imaging breakthrough for non-invasive neural activity recording, including technical details and potential implications for BCI technology",
    #     ],
    #     "report": "",
    #     "agent_loop_id": "c6ba5c31-5b76-4211-8a13-01d5f61b51a0",
    #     "user_id": "uditdasari",
    #     "more_topics_that_can_be_explored": 40,
    #     "citations": [],
    #     "raw_report_info": "",
    # }
    # final_report = ""
    # raw_report_info = ""
    # report_with_single_call = ""
    # citations = []

    # for event in report_creation_graph.stream(
    #     report_creation_state,
    #     {"recursion_limit": 1000},
    # ):
    #     for node, result in event.items():
    #         print("Calling node: " + str(node) + "\n", "result: ", result)
    #         if "report" in result:
    #             final_report = result["report"]
    #             citations = result["citations"]
    #         if "raw_report_info" in result:
    #             raw_report_info = result["raw_report_info"]

    # report_with_single_call = create_final_report(
    #     raw_report_info,
    #     "What is the current state of brain-computer interface technology and its potential implications for healthcare, ethics, and human enhancement?",
    # )

    # # Save reports to files
    # report_dir = "reports"
    # if not os.path.exists(report_dir):
    #     os.makedirs(report_dir)

    # # Save final report
    # with open(f"{report_dir}/final_report.txt", "w") as f:
    #     f.write(final_report + "\n\nCitations: " + ", ".join(citations))

    # # Save single call report
    # with open(f"{report_dir}/report_with_single_call.txt", "w") as f:
    #     f.write(report_with_single_call)

    # # Save raw report info
    # with open(f"{report_dir}/raw_report_info.txt", "w") as f:
    #     f.write(raw_report_info)
