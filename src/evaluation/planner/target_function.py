from agents.planner import call_planner_agent

def planner_target(inputs : dict):

    planner_state = call_planner_agent(query=inputs["query"])

    return {
        "plan" : planner_state.plan.model_dump(mode="json")
    }