from agents.base_model import get_model
from states.planner_state import PlannerState
from langchain.messages import SystemMessage, HumanMessage
from prompts.planner_prompt import get_planner_prompt
from langchain.agents import create_agent

model = get_model()

prompt = get_planner_prompt()


def get_planner_agent():

    agent = create_agent(
        model=model,
        system_prompt=prompt,
        state_schema=PlannerState,
    )

    return agent


def call_planner_agent(query : str):
    
    agent = get_planner_agent()
    messages = [
        HumanMessage(query),
    ]
    response = agent.invoke({"messages" : messages})

    print(response)


call_planner_agent("create a simple math game application.")