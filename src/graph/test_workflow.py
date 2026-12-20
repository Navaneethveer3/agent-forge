from pathlib import Path

from langgraph.checkpoint.memory import InMemorySaver

from graph.workflow import build_workflow

from states.planner_state import PlannerState


# project_path = str(Path(__file__).resolve().parent.parent/"workspaces")

project_path = str(Path(r"C:\Users\navan\Downloads\software_team\workspaces").resolve())

workflow = build_workflow(checkpointer=InMemorySaver())

# user_request = """
#     I want to build a simple task management application where I can manage my daily activities.

#     The application should allow me to add new tasks, view all my tasks, update a task, and delete tasks whenever I want.

#     Each task should have a title, description, due date, and status. The status should indicate whether the task is pending, in progress, or completed.

#     I also want to be able to see only the tasks that are pending or completed, so it is easier to keep track of my work.

#     Please make the application simple and easy to use. Save the tasks so that they are still available when I close and reopen the application.

#     Make sure the application handles invalid inputs properly and does not crash when something goes wrong. I would also like a clean interface and proper error messages whenever an operation fails.
#     """

user_request = """
    the UI is not seen, it is completely white in color with just boxes in the center
    """

initial_state = PlannerState(
    user_request=user_request,
    project_mode="existing",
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