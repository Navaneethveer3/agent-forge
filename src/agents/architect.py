import json
from langchain.agents import create_agent
from langchain.messages import HumanMessage

from agents.base_model import get_model
from states.planner_state import PlannerPlan
from states.architect_state import ArchitectState
from prompts.architect_prompt import get_architect_prompt
from agents.planner import call_planner_agent

model = get_model("gemini-3-flash-preview")
prompt = get_architect_prompt()

def get_architect_agent():
    return create_agent(
        model=model,
        system_prompt=prompt,
        response_format=ArchitectState,
    )

def design_architecture(
    plan : PlannerPlan,
    user_request : str,
    project_mode : str = "new",
    project_context : dict | None = None,
):
    agent = get_architect_agent()

    context_block = ""
    if project_mode == "existing" and project_context:
        context_block = f"""
    PROJECT MODE: existing
    EXISTING PROJECT CONTEXT:
    {json.dumps(project_context, indent=2)}

    Preserve the existing project's stack and structure unless the user explicitly asks to change it.
"""

    message = f"""
    USER REQUEST : {user_request}

    PROJECT_PLAN : {plan.model_dump_json(indent=2)}
{context_block}
    Design the technical architecture while respecting
    all explicitly specified user requirements.
    """

    response = agent.invoke({"messages" : [HumanMessage(message)]})

    print("\n\n ---ARCHITECT AGENT CALLED---")

    return response["structured_response"]

# plan = call_planner_agent(query="create an attendance management application.")

# architecture = design_architecture(
#     plan=plan,
#     user_request=(
#         "create an attendance management application "
#         "using react and postgresql"
#     )
# )

# print(architecture.model_dump_json(indent=4))