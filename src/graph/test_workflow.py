from pathlib import Path

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command

from agents.developer import BLOCKED_DEPLOY_TERMS, BLOCKED_TEST_PATTERN, cli_approval_handler
from agents.qa import BLOCKED_QA_SHELL_PATTERN
from graph.workflow import build_workflow, start_new_project

from states.planner_state import PlannerState
from project_manager.service import update_project


# project_path = str(Path(__file__).resolve().parent.parent/"workspaces")

project_path = str(Path(r"C:\Users\navan\Downloads\software_team\workspaces").resolve())


user_request = """
    I want to build a simple task management application where I can manage my daily activities.

    The application should allow me to add new tasks, view all my tasks, update a task, and delete tasks whenever I want.

    Each task should have a title, description, due date, and status. The status should indicate whether the task is pending, in progress, or completed.

    I also want to be able to see only the tasks that are pending or completed, so it is easier to keep track of my work.

    Please make the application simple and easy to use. Save the tasks so that they are still available when I close and reopen the application.

    Make sure the application handles invalid inputs properly and does not crash when something goes wrong. I would also like a clean interface and proper error messages whenever an operation fails.
    """

Path("data").mkdir(
    parents=True,
    exist_ok=True,
)


initial_state, config = start_new_project(user_request=user_request, project_path=project_path)


allow_deployment = any(
    keyword in user_request.lower()
    for keyword in ("deploy", "docker", "container", "kubernetes", "k8s", "helm", "terraform")
)

with SqliteSaver.from_conn_string("data/checkpoints.sqlite") as checkpointer:

    workflow = build_workflow(checkpointer=checkpointer)

    # snapshot = workflow.get_state(config)

    # print("Current state : ")
    # print(snapshot.values)

    # print("Next nodes : ")
    # print(snapshot.next)
    
    # print("Checkpoint config : ")
    # print(snapshot.config)

    result = workflow.invoke(initial_state, config=config, version="v2")

    while result.interrupts:
        active_nodes = workflow.get_state(config).next
        decisions = {}

        for item in result.interrupts:
            tool_name = item.value.get("name", "")
            cmd = item.value.get("args", {}).get("command", "")

            if any(n in active_nodes for n in ("developer_task", "developer_correction")) and tool_name == "execute":
                cmd_lower = cmd.lower()
                if not allow_deployment and any(term in cmd_lower for term in BLOCKED_DEPLOY_TERMS):
                    decisions[item.id] = {
                        "type": "reject",
                        "message": "Deployment commands are not allowed",
                    }
                    continue
                if BLOCKED_TEST_PATTERN.search(cmd_lower):
                    decisions[item.id] = {
                        "type": "reject",
                        "message": "Testing is handled by the QA Agent.",
                    }
                    continue

            if "qa" in active_nodes and tool_name == "execute" and BLOCKED_QA_SHELL_PATTERN.search(cmd):
                print(f"REJECTED QA SHELL FILE OPERATION: {cmd[:120]}")
                decisions[item.id] = {
                    "type": "reject",
                    "message": (
                        "Do not use mkdir, python -c, node -e, or shell file commands. "
                        "write_test_files creates tests/ automatically. "
                        "Write your test files under tests/ using write_test_files, "
                        "then run them with pytest, python -m unittest discover -s tests, or node tests/<file>.mjs."
                    ),
                }
                continue

            decisions[item.id] = cli_approval_handler(item)

        result = workflow.invoke(
            Command(resume=decisions),
            config=config,
            version="v2",
        )

    
    final_state = result.value

    if final_state.overall_status != "planning":
        try:
            update_project(final_state.project_id, final_state.overall_status)
        except Exception as e:
            raise ValueError(f"Cannot update the status for the project : {final_state.project_id}")

    print("\n========== WORKFLOW RESULT ==========")
    print("Project ID:", final_state.project_id)
    print("Overall Status:", final_state.overall_status)
    print("Developer Result:", final_state.developer_result)

    print("\nPROJECT PLAN :")
    print(final_state.plan)

    print("\nARCHITECTURE :")
    print(final_state.architecture)

    print("\nDEVELOPER :")
    print(final_state.developer_result)

    print("\nQA REPORT :")
    print(final_state.qa_report)

    print("\nREVIEWER REPORT :")
    print(final_state.reviewer_report)

    print("\nHOW TO RUN :")
    print(final_state.run_instructions or "Workflow did not complete; see QA/Reviewer reports above.")
