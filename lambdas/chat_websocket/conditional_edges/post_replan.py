from data_classes.plan_execute import PlanExecute


def post_replan(state: PlanExecute):
    if "response" in state and state["response"]:
        return True
    else:
        return False
