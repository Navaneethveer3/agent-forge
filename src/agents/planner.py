import json
from langgraph.channels.base import Value
from agents.base_model import get_model
from states.planner_state import PlannerPlan, PlannerState
from langchain.messages import HumanMessage
from prompts.planner_prompt import get_planner_prompt
from langchain.agents import create_agent
from uuid import uuid4

model = get_model("gemini-3-flash-preview")

prompt = get_planner_prompt()


def get_planner_agent():

    agent = create_agent(
        model=model,
        system_prompt=prompt,
        response_format=PlannerPlan,
    )

    return agent

def validate_plan(plan : PlannerPlan):
    tasks = plan.tasks
    task_ids = [task.task_id for task in tasks]
    if len(tasks) != len(set(task_ids)):
        raise ValueError("Duplicate task IDs found.")
    
    task_id_set = set(task_ids)

    for task in tasks:
        if task.task_id in task.dependencies:
            raise ValueError(f"{task.task_id} cannot depend on itself.")
        
        for dependency in task.dependencies:
            if dependency not in task_id_set:
                raise ValueError(f"Unknown dependency {dependency} "
                                f"in task {task.task_id}")
    
    in_degree = {
        task.task_id : len(task.dependencies)
        for task in tasks
    }

    dependents = {
        task.task_id : []
        for task in tasks
    }

    for task in tasks:
        for dependency in task.dependencies:
            dependents[dependency].append(task.task_id)
    
    queue = [
        task_id
        for task_id, degree in in_degree.items()
        if degree==0
    ]

    processed = 0

    while queue:
        cur = queue.pop(0)
        processed += 1
        for dependent in dependents[cur]:
            in_degree[dependent] -= 1
            if in_degree[dependent]==0:
                queue.append(dependent)
    
    if processed != len(tasks):
        raise ValueError("Circular task dependencies detected.")
    
    return True


def call_planner_agent(
    query : str,
    project_id : str | None = None,
    project_mode : str = "new",
    project_path : str = None,
    project_context : dict | None = None,
):
    project_id = project_id or str(uuid4())
    agent = get_planner_agent()

    if project_mode == "existing" and project_context:
        prompt_text = f"""
PROJECT MODE: existing
PROJECT PATH: {project_path}

EXISTING PROJECT CONTEXT:
{json.dumps(project_context, indent=2)}

USER REQUEST:
{query}
"""
    else:
        prompt_text = query

    response = agent.invoke({"messages" : [HumanMessage(prompt_text)]})

    raw_plan = response["structured_response"]

    plan = PlannerPlan.model_validate(raw_plan)

    validate_plan(plan)

    planner_state = PlannerState(
        project_id=project_id,
        project_mode=project_mode,
        project_path=project_path,
        project_context=project_context,
        plan=plan,
        messages=response["messages"],
    )


    print("\n\n ---PLANNER AGENT CALLED---")

    return planner_state

# if __name__ == "__main__":
#     result = call_planner_agent(query="create an attendance management application.")
#     print(result.model_dump_json(indent=4))