from agents.base_model import get_model
from states.planner_state import PlannerState
from langchain.messages import SystemMessage, HumanMessage
from prompts.planner_prompt import get_planner_prompt

model = get_model()

struct_model = model.with_structured_output(PlannerState)

prompt = "Design me a animation website of cartoon."

messages = [
    SystemMessage(get_planner_prompt()),
    HumanMessage(prompt),
]

response = struct_model.invoke(messages)

print(response)
