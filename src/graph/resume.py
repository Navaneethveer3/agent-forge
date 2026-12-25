from langgraph.types import Command


def resume_project(workflow, project_id : str):
    from project_manager.registry import get_project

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
        return snapshot.values
    
    if snapshot.tasks and any(task.interrupts for task in snapshot.tasks):
        raise ValueError(
            "This workflow has a pending human approval. "
            "Use the HITL resume operation with the user's decision."
        )
    
    return workflow.invoke(None, config=config)