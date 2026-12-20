from states.planner_state import PlannerState, TaskRuntime


def initialize_task_runtime(state : PlannerState):

    runtime = {}

    for task in state.plan.tasks:
        if task.agent == "developer":
            runtime[task.task_id] = TaskRuntime(status="pending")
    
    return runtime

def get_next_task(state : PlannerState):
    tasks = state.plan.tasks
    runtime = dict(state.task_runtime)
    
    for task in tasks:
        if task.task_id not in runtime:
            continue

        task_runtime = runtime[task.task_id]

        if task_runtime.status!="pending":
            continue

        dependency_statuses = [
            runtime[dependency].status
            for dependency in task.dependencies
            if dependency in runtime
        ]

        if any(status in ("failed", "blocked")
        for status in dependency_statuses):
            updated_runtime = task_runtime.model_copy(update={"status" : "blocked"})
            runtime[task.task_id] = updated_runtime
            continue

        if all(status=="success"
        for status in dependency_statuses):
            return task, runtime
        
    return None, runtime


def check_task_completion(state : PlannerState):
    runtime = state.task_runtime

    statuses = [
        task_runtime.status
        for task_runtime in runtime.values()
    ]

    if all(status=="success" for status in statuses):
        return "completed"
    
    if any(status=="failed" or status=="blocked" for status in statuses):
        return "failed"
    
    return "continue"