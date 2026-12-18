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
    builder.add_node("developer", developer_node)
    builder.add_node("qa", qa_node)
    builder.add_node("reviewer", reviewer_node)
    builder.add_node("prepare_correction", correction_node)
    builder.add_node("complete", complete_node)
    builder.add_node("human_review", human_review_node)


    builder.add_edge(START, "planner")
    builder.add_edge("planner", "architect")
    builder.add_edge("architect", "developer")
    builder.add_edge("developer", "qa")
    builder.add_edge("qa", "reviewer")

    builder.add_conditional_edges(
        "reviwer",
        route_after_review,
        {
            "complete" : "complete",
            "correction" : "prepare_correction",
            "human_review" : "human_review",
        }
    )

    builder.add_edge("prepare_correction", "developer")
    builder.add_edge("complete", END)
    builder.add_edge("human_review", END)

    return builder.compile(checkpointer=checkpointer)

