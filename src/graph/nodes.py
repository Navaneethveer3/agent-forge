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
        correction_request=state.correction_request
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



def correction_node(state : PlannerState):
    feedback = []

    if state.qa_report:
        if state.qa_report.overall_status!="passed":
            feedback.append("QA FINDINGS : ")
            feedback.extend(
                f"- {defect}"
                for defect in state.qa_report.defects
            )

            feedback.append("QA RECOMMENDATIONS : ")
            feedback.extend(
                f"- {recommendation}"
                for recommendation in state.qa_report.recommendations
            )

        
    if state.reviewer_report:
        if state.reviewer_report.overall_status=="changes_requested":
            feedback.append("\nREVIEWER FINDINGS : ")

            for finding in state.reviewer_report.findings:
                feedback.append(
                    f"- [{finding.severity.upper()}]"
                    f"{finding.file_path} : {finding.description}"
                )

                feedback.append(
                    f" Recommendation: {finding.recommendation}"
                )
            
    feedback.append(
        "\nFix the identified issues without unnecessarily "
        "changing unrelated functionality. Preserve existing "
        "requirements and architecture."
    )

    return {
        "correction_request" : "\n".join(feedback),
        "correction_attempts" : state.correction_attempts+1,
    }


def route_after_review(state : PlannerState):
    qa_passed = (
        state.qa_report is not None
        and state.qa_report.overall_status=="passed"
    )

    review_approved = (
        state.reviewer_report is not None
        and state.reviewer_report.overall_status
        in ["approved", "approved_with_suggestions"]
    )

    if qa_passed and review_approved:
        return "complete"
    elif state.correction_attempts>=3:
        return "human_review"
    return "correction"