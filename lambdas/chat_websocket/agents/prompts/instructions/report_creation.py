PROMPT = """
I'm creating a report about {user_query}.

Current Status:
- Topics already explored [explored_topics]: {explored_topics} 
  (Each topic listed here represents a very brief and concise summary of comprehensive knowledge already incorporated into the report)
- Topics to be explored [topics_to_be_explored]: {topics_to_be_explored}

Your goal is to systematically explore EVERY SINGLE topic listed in topics_to_be_explored until none remain. You must:
1. Continue exploring until ALL topics from topics_to_be_explored appear in explored_topics
2. Track your progress by comparing topics_to_be_explored against explored_topics
3. Only conclude when every single available topic has been explored - no exceptions

The final report should comprehensively cover:
- Core concepts and foundational knowledge
- Latest developments and breakthroughs
- Real-world applications and use cases
- Technical challenges and limitations
- Future implications and potential

Use the Response Aggregator Tool to explore the remaining topics. You must continue until:
✓ Every single topic in topics_to_be_explored has been explored and appears in explored_topics
✓ No topics remain unexplored
✓ You have gathered sufficient technical depth, examples, industry perspectives, and insights

Important: Each explored topic represents a very brief and concise summary of detailed knowledge that has already been researched and incorporated into the report.
Do not stop until you have explored 100% of the available topics - this is the ONLY condition for completion. 
Important: You should give a reason for continuing the exploration each time you try to continue the exploration. You should also give a reason for stopping the exploration when you try to stop the exploration.
"""
