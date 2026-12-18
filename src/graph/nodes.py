from states.planner_state import PlannerState

from agents.planner import call_planner_agent
from agents.architect import design_architecture
from agents.developer import call_developer_agent, cli_approval_handler
from agents.qa import call_qa_agent
from agents.reviewer import call_reviewer_agent




def planner_node(state : PlannerState):

    planner_state = call_planner_agent(
        query=state.user_request,
        project_mode=state.project_mode,
        project_path=state.project_path
    )

    return {
        "project_id" : planner_state.project_id,
        "plan" : planner_state.plan,
        "messages" : planner_state.messages,
        "overall_status" : "planning"
    }


def developer_node(state : PlannerState):

    developer_state = call_developer_agent(
        user_request=state.user_request,
        plan=state.plan,
        architecture=state.architecture,
        project_path=state.project_path,
        approval_handler=cli_approval_handler,
    )

    return {
        "developer_result" : developer_state["final_response"],
    }

def architect_node(state : PlannerState):

    architecture = design_architecture(
        plan=state.plan,
        user_request=state.user_request
    )

    return {
        "architecture" : architecture
    }


def qa_node(state : PlannerState):

    qa_report = call_qa_agent(
        user_request=state.user_request,
        plan=state.plan,
        architecture=state.architecture,
        project_path=state.project_path
    )

    return {
        "qa_report" : qa_report
    }


def reviewer_node(state : PlannerState):

    reviewer_report = call_reviewer_agent(
        user_request=state.user_request,
        plan=state.plan,
        architecture=state.architecture,
        project_path=state.project_path
    )

    return {
        "reviewer_report" : reviewer_report
    }