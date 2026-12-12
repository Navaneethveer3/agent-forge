from langchain.agents import AgentState

class DeveloperState(AgentState):
    user_request : str
    project_path : str
    planner_plan : dict
    architecture : dict