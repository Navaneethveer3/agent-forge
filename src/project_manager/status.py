from project_manager.registry import update_project_status

def get_workflow_status(snapshot):
    values = snapshot.values or {}

    if any(task.interrupts for task in snapshot.tasks):
        return "interrupted"
    
    overall_status = values.get("overall_status")

    if overall_status == "completed":
        return "completed"
    
    if overall_status == "failed":
        return "failed"
    
    if snapshot.next:
        return "running"
    
    return "failed"




def sync_project_status(workflow, project_id : str, thread_id : str):
    config = {
        "configurable" : {
            "thread_id" : thread_id
        }
    }

    snapshot = workflow.get_state(config)

    status = get_workflow_status(snapshot)

    update_project_status(project_id, status)

    return status