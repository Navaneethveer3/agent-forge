from states.planner_state import PlannerPlan
from agents.architect import design_architecture

def architect_target(inputs : dict):
    plan = PlannerPlan.model_validate(inputs["plan"])

    architecture = design_architecture(plan=plan, user_request=inputs["user_request"])

    return {
        "architecture" : architecture.model_dump(mode="json")
    }