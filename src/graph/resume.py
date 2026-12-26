from langgraph.types import Command

from graph.workflow import resolve_interrupt_decisions, run_with_interrupts
from project_manager.registry import get_project
from project_manager.service import update_project
from project_manager.status import sync_project_status
from states.planner_state import PlannerState


def resume_project(workflow, project_id : str):
    """Resume an existing project workflow from its latest SQLite checkpoint."""
    project = get_project(project_id)

    if project is None:
        raise ValueError(f"Project {project_id} not found.")

    if project.status == "completed":
        raise ValueError("Project workflow is already completed.")

    config = {
        "configurable" : {
            "thread_id" : project.thread_id
        }
    }

    snapshot = workflow.get_state(config)

    if not snapshot.values:
        raise ValueError("No saved workflow state found.")

    if not snapshot.next:
        sync_project_status(workflow, project.project_id, project.thread_id)
        return PlannerState.model_validate(snapshot.values)

    user_request = snapshot.values.get("user_request") or ""
    allow_deployment = any(
        keyword in user_request.lower()
        for keyword in ("deploy", "docker", "container", "kubernetes", "k8s", "helm", "terraform")
    )

    pending_interrupts = getattr(snapshot, "interrupts", None) or [
        interrupt
        for task in snapshot.tasks
        for interrupt in task.interrupts
    ]

    if pending_interrupts:
        decisions = resolve_interrupt_decisions(
            pending_interrupts, snapshot.next, allow_deployment=allow_deployment
        )
        resume_input = Command(resume=decisions)
    else:
        resume_input = None

    try:
        final_state = run_with_interrupts(
            workflow, resume_input, config=config, allow_deployment=allow_deployment
        )
        sync_project_status(workflow, project.project_id, project.thread_id)
        return final_state
    except Exception:
        try:
            sync_project_status(workflow, project.project_id, project.thread_id)
        except Exception:
            update_project(project.project_id, "failed")
        raise