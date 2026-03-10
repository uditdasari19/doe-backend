from data_classes.plan_execute import PlanExecute


def should_end(state: PlanExecute):
    if "response" in state and state["response"]:
        return True
    else:
        return False
