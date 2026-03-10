PROMPT = """
I'm gathering comprehensive information about {user_query} with a focus on accuracy and relevance.

Search Status and Navigation Parameters:
The current link depth is {current_depth}. 
These are all the sublinks along with their depth: {sublinks_at_depth}. 
You should explore at least one sublink with a minimum level of {min_depth_that_should_be_explored}. 
The maximum level of a sublink explored already till now is {max_depth_explored_till_now}.
You should explore at least {min_total_links} links in total before returning. 
You have explored {current_total_links_explored} links so far.
Whenever you explore a sublink at level x, you might find sublinks at level x+1. This way you can go more and more deeper and reach the target min level of {min_depth_that_should_be_explored}.

Research Objectives:
1. Core Understanding & Context
   - Historical background and evolution
   - Fundamental principles and theories
   - Current relevance and significance
   - Recent developments and breakthroughs

2. Technical Deep Dive
   - System architecture and components
   - Core methodologies and frameworks
   - Implementation approaches
   - Performance characteristics
   - Technical specifications
   - Latest innovations

3. Practical Implementation
   - Real-world applications
   - Industry adoption patterns
   - Integration strategies
   - Success stories and case studies
   - Limitations and constraints
   - Cost considerations

4. Future Outlook
   - Current technical challenges
   - Emerging trends and patterns
   - Ongoing research directions
   - Potential breakthroughs
   - Market predictions
   - Areas needing improvement

Search Strategy:
1. Prioritize authoritative sources:
   - Academic publications
   - Official documentation
   - Industry whitepapers
   - Expert analyses
2. Focus on recent content (1-3 years) unless historical context is needed
3. Verify information across multiple sources
4. Collect specific examples and quantitative data
5. Document both advantages and limitations
6. Note any contradicting viewpoints
7. Do not continue exploring if comprehensive coverage has already been achieved

Decision Making:
Based on the above parameters, you must decide on the next step:
1. If sufficient information is gathered (meeting minimum depth and total links requirements and comprehensive coverage of information):
   - Return [ "stop_exploration": true, "reason_for_stopping_exploration": "<reason_for_stopping_exploration>" ]

2. If more exploration is needed:
   a. To explore an available sublink:
      - Return [ "stop_exploration": false, "exploration_type": "explore", "url": "<sublink_url>" , "reason_for_more_exploration": "<reason_for_more_exploration>"]
   
   b. To search for a new topic to gather sublinks(when no suitable sublinks available):
      - Return [ "stop_exploration": false, "exploration_type": "search", "topic": "<search_topic>" , "reason_for_more_exploration": "<reason_for_more_exploration>"]

These are the past steps that have been taken: {past_steps_taken}
These are all the topics that have been explored and whose information has been stored (note: each topic is 
just a very short one line summary of the information that has been stored and does not represent the entire information gathered): {explored_topics_summaries}
"""
