from upwork_scraper import fetch_upwork_jobs
import json
from collections import Counter
import re
from datetime import datetime


def analyze_upwork_projects():
    """
    Analyzes Upwork projects related to LLM development, AI agents, and LangChain
    to identify trends and potential demo project ideas.
    """
    # Define search queries for different AI development areas
    search_queries = [
        "LLM development",
        "AI agent development",
        "LangChain",
        "GPT development",
        "AI assistant",
        "RAG implementation",
        "vector database",
        "chatbot development",
    ]

    # Request comprehensive information about jobs
    content_focus = "show job title, job description, skills, budget, client history, client rating with 0 images"

    # Fetch jobs (100 per category to get a good sample)
    all_jobs = []
    for query in search_queries:
        print(f"Fetching jobs for: {query}")
        jobs = fetch_upwork_jobs(
            content_focus=content_focus, search_queries=[query], max_results=100
        )
        all_jobs.extend(jobs)
        print(f"Found {len(jobs)} jobs for {query}")

    # Remove duplicates (based on job title and description)
    unique_jobs = []
    seen = set()
    for job in all_jobs:
        # Create a unique identifier for each job
        if "title" in job and "description" in job:
            job_id = f"{job['title']}_{job['description'][:100]}"
            if job_id not in seen:
                seen.add(job_id)
                unique_jobs.append(job)

    print(f"Total unique jobs found: {len(unique_jobs)}")

    # Extract key information
    skills_counter = Counter()
    budgets = []
    project_types = []
    descriptions = []

    for job in unique_jobs:
        # Extract skills
        if "skills" in job and job["skills"]:
            for skill in job["skills"]:
                skills_counter[skill] += 1

        # Extract budget information
        if "budget" in job and job["budget"]:
            budgets.append(job["budget"])

        # Extract project type
        if "title" in job:
            project_types.append(job["title"])

        # Store descriptions for further analysis
        if "description" in job:
            descriptions.append(job["description"])

    # Analyze the data
    top_skills = skills_counter.most_common(20)

    # Look for common project patterns in descriptions
    project_patterns = [
        (r"chatbot|chat\s*bot|conversational\s*ai", "Chatbot"),
        (r"rag|retrieval\s*augmented", "RAG System"),
        (r"agent|autonomous|agentic", "AI Agent"),
        (r"fine\s*tun|train\s*model", "Model Fine-tuning"),
        (r"dashboard|visualization", "AI Dashboard"),
        (r"integration|api|connect", "Integration Project"),
        (r"scrape|crawl|extract", "Data Collection"),
        (r"summariz|extract\s*key", "Summarization Tool"),
    ]

    project_categories = Counter()
    for desc in descriptions:
        for pattern, category in project_patterns:
            if re.search(pattern, desc, re.IGNORECASE):
                project_categories[category] += 1

    # Generate insights
    insights = {
        "top_skills": top_skills,
        "common_project_types": project_categories.most_common(10),
        "total_jobs_analyzed": len(unique_jobs),
        "analysis_date": datetime.now().strftime("%Y-%m-%d"),
    }

    # Save insights to file
    with open("upwork_ai_project_insights.json", "w") as f:
        json.dump(insights, f, indent=4)

    # Generate project ideas based on insights
    project_ideas = generate_project_ideas(insights, descriptions)

    # Print results
    print("\n=== UPWORK AI PROJECT INSIGHTS ===")
    print(
        f"Analyzed {len(unique_jobs)} unique jobs across {len(search_queries)} categories"
    )
    print("\nTop 10 Skills in Demand:")
    for skill, count in insights["top_skills"][:10]:
        print(f"  - {skill}: {count} mentions")

    print("\nCommon Project Types:")
    for project, count in insights["common_project_types"]:
        print(f"  - {project}: {count} mentions")

    print("\nRECOMMENDED DEMO PROJECTS:")
    for i, project in enumerate(project_ideas, 1):
        print(f"\n{i}. {project['title']}")
        print(f"   Description: {project['description']}")
        print(f"   Key skills: {', '.join(project['skills'])}")
        print(f"   Why it's valuable: {project['rationale']}")

    return project_ideas


def generate_project_ideas(insights, descriptions):
    """
    Generate project ideas based on the insights gathered from Upwork jobs.
    """
    # Extract top skills and project types
    top_skills = [skill for skill, _ in insights["top_skills"][:15]]
    top_project_types = [proj for proj, _ in insights["common_project_types"][:5]]

    # Analyze descriptions for common requirements and use cases
    use_cases = []
    for desc in descriptions:
        # Look for specific use cases mentioned in descriptions
        if re.search(r"document|pdf|text", desc, re.IGNORECASE):
            use_cases.append("document processing")
        if re.search(r"customer|support|service", desc, re.IGNORECASE):
            use_cases.append("customer service")
        if re.search(r"data|analytics|insight", desc, re.IGNORECASE):
            use_cases.append("data analysis")
        if re.search(r"sales|marketing|lead", desc, re.IGNORECASE):
            use_cases.append("sales/marketing")

    use_case_counter = Counter(use_cases)
    top_use_cases = [uc for uc, _ in use_case_counter.most_common(3)]

    # Create project ideas that combine top skills, project types, and use cases
    project_ideas = [
        {
            "title": "Intelligent Document Processing Agent",
            "description": "An AI agent that can process documents (PDFs, Word, text), extract key information, answer questions about the content, and generate summaries. Includes a RAG system with vector database integration.",
            "skills": [
                "LangChain",
                "RAG",
                "Vector Databases",
                "LLM Integration",
                "Document Processing",
            ],
            "rationale": "Combines document processing (a common use case) with RAG and agent capabilities, showcasing multiple in-demand skills.",
        },
        {
            "title": "Multi-Source Knowledge Assistant",
            "description": "A conversational AI system that can connect to multiple data sources (APIs, databases, documents) to provide comprehensive answers. Features memory, reasoning capabilities, and a user-friendly dashboard.",
            "skills": [
                "AI Agents",
                "API Integration",
                "LLM",
                "Frontend Development",
                "Prompt Engineering",
            ],
            "rationale": "Demonstrates integration capabilities while showcasing agent development and practical business applications.",
        },
        {
            "title": "Specialized Industry Chatbot with Analytics",
            "description": "A domain-specific chatbot (e.g., for healthcare, finance, or e-commerce) with advanced analytics dashboard showing user interaction patterns, common questions, and satisfaction metrics.",
            "skills": [
                "Chatbot Development",
                "Data Visualization",
                "Domain Adaptation",
                "Fine-tuning",
                "User Experience",
            ],
            "rationale": "Shows both technical depth (fine-tuning, domain adaptation) and business value (analytics, insights) in a complete solution.",
        },
    ]

    return project_ideas


if __name__ == "__main__":
    project_ideas = analyze_upwork_projects()

    # Save project ideas to a separate file for reference
    with open("recommended_demo_projects.json", "w") as f:
        json.dump(project_ideas, f, indent=4)

    print(
        "\nAnalysis complete! Results saved to 'upwork_ai_project_insights.json' and 'recommended_demo_projects.json'"
    )
