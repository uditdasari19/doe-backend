from langchain_anthropic import ChatAnthropic
from tools.web_search.serp.google_search import google_search
from tools.web_search.zenrows import fetch_website_content_in_markdown
from typing import List, Set, Tuple
from pydantic import BaseModel
import time

llm = ChatAnthropic(model="claude-3-5-sonnet-20241022", temperature=0)


def get_search_results(query: str, num_results: int = 10):
    """
    Performs a Google search and returns a list of result URLs.

    Args:
        query (str): The search query to execute
        num_results (int): Number of results to return (default: 10)

    """
    # Execute search query
    search_response = google_search.invoke({"query": query, "num_results": num_results})

    return search_response


class RelevantLinks(BaseModel):
    links: List[str]


def extract_relevant_links(
    text: str, content_focus: str, max_links: int = 2
) -> List[str]:
    """
    Extracts relevant links from text based on content focus using LLM.

    Args:
        text (str): The text containing links to analyze
        content_focus (str): What kind of links/content we're looking for
        max_links (int): Maximum number of links to return (default: 2)

    Returns:
        List[str]: List of relevant links (max 2)
    """
    prompt = f"""
    Given the following text and content focus, identify the most relevant links (maximum {max_links}).
    Only return links that are directly relevant to the content focus.
    Return the links in order of relevance.

    Content Focus: {content_focus}

    Text:
    {text}

    Extract and return ONLY the relevant links as a JSON list.
    The response should be a valid JSON array of strings containing only the URLs.
    """

    structured_llm = llm.with_structured_output(RelevantLinks)
    
    for attempt in range(5):
        try:
            response = structured_llm.invoke(prompt)
            return response.links[:max_links]
        except Exception as e:
            if attempt == 4:  # Last attempt
                raise e
            wait_time = (2 ** attempt) * 1  # Exponential backoff: 1, 2, 4, 8, 16 seconds
            print(f"Attempt {attempt + 1} failed. Retrying in {wait_time} seconds...")
            time.sleep(wait_time)


def update_report(existing_report: str, new_content: str, content_focus: str) -> str:
    """
    Updates an existing report with new content based on specified focus areas.

    Args:
        existing_report (str): The current report content
        new_content (str): New content to be integrated into the report
        content_focus (str): Instructions on what information to extract from new content
            and how to integrate it into the existing report

    Returns:
        str: The updated report with new content integrated
    """
    prompt = f"""
    You are tasked with updating a research report by integrating new content.

    Existing Report:
    {existing_report}

    New Content to Integrate:
    {new_content}

    Focus Areas for Integration:
    {content_focus}

    Please analyze the new content, extract the relevant information based on the focus areas,
    and integrate it naturally into the existing report. Maintain a cohesive flow and avoid
    redundancy. Return the complete updated report.
    """

    for attempt in range(5):
        try:
            updated_report = llm.invoke(prompt).content
            return updated_report
        except Exception as e:
            if attempt == 4:  # Last attempt
                raise e
            wait_time = (2 ** attempt) * 1  # Exponential backoff: 1, 2, 4, 8, 16 seconds
            print(f"Attempt {attempt + 1} failed. Retrying in {wait_time} seconds...")
            time.sleep(wait_time)


def process_links_recursively(
    links: list[str], level: int, query: str, citations: Set[str] = None
) -> Tuple[str, Set[str]]:
    """
    Recursively processes links, scrapes their content, and builds a comprehensive report.
    At each level, it extracts relevant links from the content and processes them in the next level.

    Args:
        links (list[str]): List of URLs to process (max 2 per level)
        level (int): Current depth level of processing
        query (str): Original search query to maintain context
        citations (Set[str]): Set to track all processed URLs for citations

    Returns:
        Tuple[str, Set[str]]: Generated report and set of all citations
    """
    if citations is None:
        citations = set()

    print(f"Processing links at level {level}")
    # Initialize empty report
    report = ""

    # Store all new links found for recursive processing
    all_new_links = set()

    # Process current level links (max 2)
    for link in links[:2]:
        try:
            # Fetch content from the current link with exponential backoff
            content = None
            for attempt in range(5):
                try:
                    content = fetch_website_content_in_markdown.invoke({"url": link})
                    break
                except Exception as e:
                    if attempt == 4:  # Last attempt
                        raise e
                    wait_time = (2 ** attempt) * 1
                    print(f"Attempt {attempt + 1} failed. Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)

            if content is None:
                continue

            # Add link to citations only if content was successfully fetched
            citations.add(link)

            # Define focus instructions for content integration
            content_focus = f"""
            Focus on extracting information that:
            1. Directly relates to the search query: "{query}"
            2. Provides new insights not already covered in the report
            3. Supports or challenges existing information
            4. Adds specific details, examples, or evidence
            """

            # Update the report with new content
            report = update_report(
                existing_report=report, new_content=content, content_focus=content_focus
            )

            # If we haven't reached the bottom level yet, extract relevant links
            if level > 1:
                new_links = extract_relevant_links(
                    text=content,
                    content_focus=f"Links that provide additional information about: {query}",
                    max_links=2,
                )
                # Only add links we haven't processed yet
                all_new_links.update(
                    [link for link in new_links if link not in citations]
                )

        except Exception as e:
            print(f"Error processing link {link}: {str(e)}")
            continue

    # Recursive call for next level if we have new links and haven't reached bottom level
    if level > 1 and all_new_links:
        next_level_report, updated_citations = process_links_recursively(
            links=list(all_new_links)[:2], level=level - 1, query=query, citations=citations
        )

        # Integrate the next level's report into the current report
        report = update_report(
            existing_report=report,
            new_content=next_level_report,
            content_focus=f"Integrate deeper research findings while maintaining coherence with the main topic: {query}",
        )
        citations.update(updated_citations)

    return report, citations


def execute_deep_research(query: str) -> str:
    """
    Executes deep research on a given query by:
    1. Determining optimal number of search results to consider
    2. Getting search results
    3. Determining optimal recursion depth
    4. Processing links recursively to generate comprehensive report

    Args:
        query (str): The user's research query

    Returns:
        str: Comprehensive research report with citations
    """
    # Determine optimal number of search results
    num_results_prompt = f"""
    Given the research query: "{query}"
    Determine the optimal number of initial search results to consider (between 3 and 20).
    Consider:
    - Query complexity and breadth
    - Need for diverse sources
    - Specificity of the topic

    Return ONLY a number between 3 and 20.
    """
    
    for attempt in range(5):
        try:
            num_results_str = llm.invoke(num_results_prompt).content.strip()
            num_results = min(max(int(num_results_str), 3), 20)  # Ensure within bounds
            break
        except Exception as e:
            if attempt == 4:  # Last attempt
                raise e
            wait_time = (2 ** attempt) * 1  # Exponential backoff: 1, 2, 4, 8, 16 seconds
            print(f"Attempt {attempt + 1} failed. Retrying in {wait_time} seconds...")
            time.sleep(wait_time)

    # Get search results
    search_results = get_search_results(query, num_results)
    initial_links = extract_relevant_links(
        text=search_results,
        content_focus=f"Links that provide additional information about: {query}",
        max_links=2,
    )

    # Determine optimal recursion depth
    depth_prompt = f"""
    Given the research query: "{query}"
    Determine the optimal depth for recursive link processing (between 1 and 10).
    Consider:
    - Topic complexity
    - Need for in-depth analysis
    - Likelihood of finding valuable nested information
    - Risk of going too broad

    Return ONLY a number between 1 and 10.
    """
    
    for attempt in range(5):
        try:
            depth_str = llm.invoke(depth_prompt).content.strip()
            depth = min(max(int(depth_str), 1), 10)  # Ensure within bounds
            break
        except Exception as e:
            if attempt == 4:  # Last attempt
                raise e
            wait_time = (2 ** attempt) * 1  # Exponential backoff: 1, 2, 4, 8, 16 seconds
            print(f"Attempt {attempt + 1} failed. Retrying in {wait_time} seconds...")
            time.sleep(wait_time)

    # Process links recursively and generate report
    final_report, citations = process_links_recursively(
        links=initial_links, level=depth, query=query
    )

    # Add citations section to the report
    citations_section = "\n\nCitations:\n" + "\n".join(sorted(citations))
    final_report_with_citations = final_report + citations_section

    # Write report to file
    filename = f"research_report_{int(time.time())}.txt"
    with open(filename, 'w') as f:
        f.write(final_report_with_citations)
    
    return final_report_with_citations

# Save report to file instead of printing
execute_deep_research(
    "What are the latest developments and potential implications of using large language models for scientific research, focusing on peer-reviewed studies from the past year that examine both benefits and risks?"
)
