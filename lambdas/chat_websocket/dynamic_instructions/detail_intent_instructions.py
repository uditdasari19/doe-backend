from data_classes.detail_intent import DetailIntent
from agents.main_agent import AGENT_NAME as MAIN_AGENT_NAME
from agents_as_tools.info_agent import AGENT_NAME as INFO_AGENT_NAME
from agents_as_tools.memory_agent import AGENT_NAME as MEMORY_AGENT_NAME
from agents_as_tools.smart_agent import AGENT_NAME as SMART_AGENT_NAME

def get_detail_intent_instructions(detail_intent: DetailIntent):
    if detail_intent == DetailIntent.DETAILED:
        return {}
    elif detail_intent == DetailIntent.CONCISE:
        return {}
    else:
        raise ValueError(f"Invalid detail intent: {detail_intent}")
