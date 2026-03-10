import uuid
from llm_utils.gemini import GeminiPro1_5, query_gemini_pro_1_5


async def create_final_report(
    raw_report_info: str, user_query: str, resource_usage_tracker_id: str
):
    prompt = f"""You are a professional report writer creating a comprehensive report about: {user_query}

    Create an engaging, well-structured report that flows naturally while maintaining academic rigor. The report must be at least 5 pages long (approximately 2500+ words) with detailed coverage of each section. The report should:

    1. Begin with a compelling title that accurately reflects the topic
       • Use centered text formatting with "# Title"
       • Add a decorative separator below (e.g., "═══════════════")

    2. Open with an executive summary or introduction that:
       • Provides context and significance of the topic
       • Engages the reader with current relevance
       • Sets up the key themes to be explored
       • Uses italics for key terms or emphasis where appropriate

    3. Include multiple main sections that:
       • Flow logically from one to another
       • Use clear, descriptive headings with "## " prefix
       • Use subheadings with "### " prefix
       • Break down complex topics into digestible segments
       • Provide specific examples and case studies where relevant
       • Include visual breaks ("---") between major sections
       • Use bullet points (•) for lists and key points

    4. Cover essential aspects such as:
       • Current state and recent developments
       • Key concepts and principles
       • Practical applications and implications
       • Challenges and limitations
       • Future outlook and opportunities

    5. End with a conclusion that:
       • Synthesizes the main insights
       • Discusses future implications
       • Provides forward-looking perspective
       • Ends with a memorable closing statement

    Style Guidelines:
    • Write in a clear, professional tone
    • Ensure comprehensive coverage with minimum 2500 words
    • Include detailed examples and explanations in each section
    • Use engaging, accessible language while maintaining technical accuracy
    • Break up long paragraphs for readability (4-5 sentences maximum)
    • Employ consistent formatting for emphasis:
      - Bold for important concepts
      - Italics for definitions or emphasis
      - Bullet points for lists
    • Use indentation for nested information
    • Add white space between sections for better readability
    • Avoid academic citations or references in the text

    Use this researched information to create the report (separated by newlines):
    {raw_report_info}

    Create a comprehensive, detailed report (minimum 5 pages / 2500 words) that directly addresses: {user_query}"""

    response = await GeminiPro1_5(resource_usage_tracker_id=resource_usage_tracker_id).ainvoke(
        prompt
    )

    return response.content
