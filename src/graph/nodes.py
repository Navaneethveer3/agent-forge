from langchain_core.runnables import RunnableConfig
from langgraph.errors import GraphBubbleUp
from states.planner_state import PlannerState

from agents.planner import call_planner_agent
from agents.architect import design_architecture
from agents.developer import *
from agents.qa import call_qa_agent
from agents.reviewer import call_reviewer_agent

from graph.task_scheduler import *

from project_manager.registry import update_project_path, update_project_name




def planner_node(state : PlannerState):

    planner_state = call_planner_agent(
        query=state.user_request,
        project_id=state.project_id,
        project_mode=state.project_mode,
        project_path=state.project_path,
        project_context=state.project_context,
    )

    if state.project_mode == "new" and state.project_id and planner_state.plan:
        update_project_name(state.project_id, planner_state.plan.name)

    return {
        "project_id" : planner_state.project_id,
        "plan" : planner_state.plan,
        "messages" : planner_state.messages,
        "task_runtime" : initialize_task_runtime(planner_state),
        "overall_status" : "planning",
    }


def developer_node(state : PlannerState, config : RunnableConfig):

    developer_state = call_developer_agent(
        user_request=state.user_request,
        plan=state.plan,
        architecture=state.architecture,
        project_path=state.project_path,
        approval_handler=cli_approval_handler,
        correction_request=state.correction_request,
        verified_environment=state.verified_environment,
        config=config,
    )

    return {
        "developer_result" : developer_state["final_response"],
        "verified_environment" : developer_state["verified_environment"],
    }

def architect_node(state : PlannerState):

    architecture = design_architecture(
        plan=state.plan,
        user_request=state.user_request,
        project_mode=state.project_mode,
        project_context=state.project_context,
    )

    project_name = state.plan.name

    project_path = state.project_path

    if state.project_mode == "new" and state.project_path and state.plan:
        safe_name = re.sub(r'[^A-Za-z0-9._-]+','_',state.plan.name).strip('._-') or "project"
        base_dir = Path(project_path).resolve()
        target_dir = (base_dir / safe_name).resolve()

        if not target_dir.is_relative_to(base_dir):
            raise ValueError(f"Invalid project folder name : {project_name}")
        
        target_dir.mkdir(parents=True, exist_ok=True)

        project_path = str(target_dir)

        if state.project_id:    
            update_project_path(state.project_id, project_path)

    return {
        "architecture" : architecture,
        "project_path" : project_path,
    }


def qa_node(state : PlannerState, config : RunnableConfig):

    qa_report = call_qa_agent(
        user_request=state.user_request,
        plan=state.plan,
        architecture=state.architecture,
        project_path=state.project_path,
        verified_environment=state.verified_environment,
        config=config,
    )

    return {
        "qa_report" : qa_report
    }


def reviewer_node(state : PlannerState, config : RunnableConfig):

    reviewer_report = call_reviewer_agent(
        user_request=state.user_request,
        plan=state.plan,
        architecture=state.architecture,
        project_path=state.project_path,
        config=config,
    )

    return {
        "reviewer_report" : reviewer_report
    }



def correction_node(state : PlannerState):
    feedback = []

    if state.qa_report:
        if state.qa_report.overall_status!="success":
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
    qa_status = state.qa_report.overall_status if state.qa_report else None
    review_status = state.reviewer_report.overall_status if state.reviewer_report else None
    print(f"\n[Review Gate] QA={qa_status}, Reviewer={review_status}, CorrectionAttempts={state.correction_attempts}")

    qa_passed = qa_status == "success"
    review_approved = review_status in ["approved", "approved_with_suggestions"]

    if qa_passed and review_approved:
        return "complete"
    elif state.correction_attempts >= 2:
        return "human_review"
    return "correction"



def task_scheduler_node(state : PlannerState):
    task = get_next_task(state)

    if task is None:
        return {
            "cur_task_id" : None,
            "task_runtime" : state.task_runtime,
        }
    
    updated_runtime = state.task_runtime.copy()

    current = updated_runtime[task.task_id]

    updated_runtime[task.task_id] = current.model_copy(
        update={
            "status" : "running",
            "attempts" : current.attempts+1,
        }
    )

    return {
        "cur_task_id" : task.task_id,
        "task_runtime" : updated_runtime,
    }



def task_dispatcher_node(state : PlannerState):
    task, runtime = get_next_task(state)

    if task is None:
        return {
            "cur_task_id" : None,
            "task_runtime" : runtime
        }
    
    current_runtime = runtime[task.task_id]

    runtime[task.task_id] = current_runtime.model_copy(
        update={
            "status" : "running",
            "attempts" : current_runtime.attempts+1,
        }
    )

    return {
        "cur_task_id" : task.task_id,
        "task_runtime" : runtime,
    }


def update_task_result(state : PlannerState, task_id : str, success : bool,
                    result : str | None = None, error : str | None = None, output_files=None):
    
    runtime = dict(state.task_runtime)

    current_runtime = runtime[task_id]

    runtime[task_id] = current_runtime.model_copy(
        update={
            "status" : "success" if success else "failed",
            "result" : result,
            "error" : error,
            "output_files" : output_files or [],
        }
    )

    return {
        "task_runtime" : runtime,
        "task_retry_feedback" : None,
    }



def get_current_task(state : PlannerState):
    if state.cur_task_id is None:
        raise ValueError("No task is currently selected.")
    
    for task in state.plan.tasks:
        if task.task_id==state.cur_task_id:
            return task
    
    raise ValueError(f"Task {state.cur_task_id} was not found in the plan.")



def create_single_task_plan(state : PlannerState):
    current_task = get_current_task(state)

    return state.plan.model_copy(
        update={
            "tasks" : [current_task]
        }
    )





def developer_task_node(state : PlannerState, config : RunnableConfig):
    task = get_current_task(state)

    single_task_plan = create_single_task_plan(state)

    try:
        result = run_developer_task(
            user_request=state.user_request,
            plan=single_task_plan,
            architecture=state.architecture,
            project_path=state.project_path,
            task=task,
            project_id=state.project_id,
            correction_request=state.task_retry_feedback,
            verified_environment=state.verified_environment,
            config=config,
        )

        update = update_task_result(
            state=state,
            task_id=task.task_id,
            success=True,
            result=result["final_response"],
        )
        update["developer_result"] = result["final_response"]
        update["verified_environment"] = result["verified_environment"]
        return update
    
    except GraphBubbleUp:
        raise

    except Exception as error:

        return update_task_result(
            state=state,
            task_id=task.task_id,
            success=False,
            error=str(error),
        )
    


def route_after_task(state : PlannerState):
    task_id = state.cur_task_id

    if task_id is None:
        return "dispatch"
    
    runtime = state.task_runtime[task_id]
    
    if runtime.status=="success":
        return "dispatch"
    
    if runtime.status=="failed":
        if runtime.attempts<runtime.max_attempts:
            return "retry"
        
        return "dispatch"
    
    return "dispatch"


def prepare_task_retry_node(state : PlannerState):
    task_id = state.cur_task_id
    runtime = dict(state.task_runtime)
    current = runtime[task_id]

    runtime[task_id] = current.model_copy(
        update={
            "status" : "running",
            "attempts" : current.attempts + 1,
        }
    )

    feedback = f"""
    The previous execution attempt failed.

    ERROR:
    {current.error}

    PREVIOUS RESULT:
    {current.result}

    Please investigate the error and correct the implementation.
    Continue working only on task {task_id}.
    """

    return {
        "task_runtime" : runtime,
        "task_retry_feedback" : feedback,
    }




def route_task_dispatcher(state : PlannerState):
    completion = check_task_completion(state)

    if completion=="completed":
        return "qa"
    
    if completion=="failed":
        return "failure"
    
    return "execute_task"



def workflow_failure_node(state : PlannerState):
    failed_tasks = []
    blocked_tasks = []

    for task_id, runtime in state.task_runtime.items():
        if runtime.status=="failed":
            failed_tasks.append(
                f"{task_id}: {runtime.error}"
            )
        
        elif runtime.status=="blocked":
            blocked_tasks.append(task_id)
    

    failure_message = "Development workflow could not complete"

    if failed_tasks:
        failure_message += (
            "\nFailed Tasks:\n"
            + "\n".join(failed_tasks)
        )
    
    if blocked_tasks:
        failure_message += (
            "\nBlocked Tasks:\n"
            + "\n".join(blocked_tasks)
        )
    
    return {
        "overall_status" : "failed",
        "developer_result" : failure_message,
    }



def development_completed_node(state : PlannerState):
    return {
        "developer_result" : "All development tasks completed successfully."
    }