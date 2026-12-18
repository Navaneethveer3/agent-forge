from pathlib import Path

from langgraph.checkpoint.memory import InMemorySaver

from graph.workflow import build_workflow

from states.planner_state import PlannerState


# project_path = str(Path(__file__).resolve().parent.parent/"workspaces")

project_path = str(Path(r"C:\Users\navan\Downloads\software_team\workspaces").resolve())

workflow = build_workflow(checkpointer=InMemorySaver())

initial_state = PlannerState(
    user_request="Build a calculator application using python",
    project_mode="new",
    project_path=project_path
)

config = {
    "configurable" : {
        "thread_id" : "agent-forge-test-001"
    }
}

result = workflow.invoke(initial_state, config=config)

print("\nPROJECT PLAN :")
print(result["plan"])

print("\nARCHITECTURE :")
print(result["architecture"])

print("\nDEVELOPER :")
print(result["developer_result"])

print("\nQA REPORT :")
print(result["qa_report"])

print("\nREVIEWER REPORT :")
print(result["reviewer_report"])