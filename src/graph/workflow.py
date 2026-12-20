from langgraph.graph import StateGraph, START, END

from states.planner_state import PlannerState

from graph.nodes import *



def complete_node(state : PlannerState):
    return {
        "overall_status" : "completed"
    }

def human_review_node(state : PlannerState):
    return {
        "overall_status" : "failed"
    }

def build_workflow(checkpointer=None):

    builder = StateGraph(PlannerState)

    builder.add_node("planner", planner_node)
    builder.add_node("architect", architect_node)
    builder.add_node("dispatcher", task_dispatcher_node)
    builder.add_node("developer_task", developer_task_node)
    builder.add_node("prepare_task_retry", prepare_task_retry_node)
    builder.add_node("qa", qa_node)
    builder.add_node("reviewer", reviewer_node)
    builder.add_node("prepare_correction", correction_node)
    builder.add_node("developer_correction", developer_node)
    builder.add_node("complete", complete_node)
    builder.add_node("failure", workflow_failure_node)
    builder.add_node("human_review", human_review_node)


    builder.add_edge(START, "planner")
    builder.add_edge("planner", "architect")
    builder.add_edge("architect", "dispatcher")

    builder.add_conditional_edges(
        "dispatcher",
        route_task_dispatcher,
        {
            "execute_task" : "developer_task",
            "qa" : "qa",
            "failure" : "failure",
        }
    )

    builder.add_conditional_edges(
        "developer_task",
        route_after_task,
        {
            "dispatch" : "dispatcher",
            "retry" : "prepare_task_retry",
        }
    )

    builder.add_edge("prepare_task_retry", "developer_task")


    builder.add_edge("qa", "reviewer")

    builder.add_conditional_edges(
        "reviewer",
        route_after_review,
        {
            "complete" : "complete",
            "correction" : "prepare_correction",
            "human_review" : "human_review",
        }
    )

    builder.add_edge("prepare_correction", "developer_correction")
    builder.add_edge("developer_correction", "qa")

    builder.add_edge("complete", END)
    builder.add_edge("failure", END)
    builder.add_edge("human_review", END)

    return builder.compile(checkpointer=checkpointer)

