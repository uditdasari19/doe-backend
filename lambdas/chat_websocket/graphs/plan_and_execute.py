from data_classes.plan_execute import PlanExecute
from conditional_edges.should_end import should_end
from langgraph.graph import END, StateGraph

print("came to 4th line")
from nodes.execute_step import execute_step

print("came to 6th line")
from nodes.plan_step import plan_step

print("imported plan step")
from nodes.replan_step import replan_step

print("imported reflection step")
print("all imports done in plan and execute")


def plan_and_execute():
    workflow = StateGraph(PlanExecute)

    workflow.add_node("planner", plan_step)
    workflow.add_node("agent", execute_step)
    workflow.add_node("replan", replan_step)

    workflow.set_entry_point("planner")

    workflow.add_conditional_edges("planner", should_end, {True: END, False: "agent"})

    workflow.add_edge("agent", "replan")
    workflow.add_conditional_edges(
        "replan",
        should_end,
        {
            True: END,
            False: "agent",
        },
    )

    graph = workflow.compile()

    return graph
