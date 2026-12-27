from pathlib import Path
from langgraph.checkpoint.sqlite import SqliteSaver
from project_manager.display import select_project
from graph.resume import resume_project
from project_manager.service import create_project
from graph.workflow import build_workflow, execute_new_project, execute_existing_project
from project_manager.database import initialize_db
from project_manager.service import create_existing_project


PROJECT_ROOT = Path(__file__).resolve().parent.parent / "workspaces"
CHECKPOINT_DB = Path(__file__).resolve().parent / "memory" / "checkpoints.db"


def main():
    initialize_db()
    PROJECT_ROOT.mkdir(parents=True, exist_ok=True)
    CHECKPOINT_DB.parent.mkdir(parents=True, exist_ok=True)

    print("1. Create a new project")
    print("2. Open an existing project")
    print("3. Open a project from your pc")

    try:
        choice = int(input("Choose an option : "))
    except ValueError:
        print("Invalid option. Please enter 1, 2, or 3.")
        return

    if choice not in (1, 2, 3):
        print("Invalid option.")
        return

    with SqliteSaver.from_conn_string(str(CHECKPOINT_DB)) as checkpointer:
        workflow = build_workflow(checkpointer=checkpointer)

        if choice == 1:
            user_request = input("Enter your request : ").strip()
            if not user_request:
                print("Project request cannot be empty.")
                return

            project = create_project(project_path=str(PROJECT_ROOT.resolve()))
            result = execute_new_project(
                workflow=workflow,
                project=project,
                user_request=user_request,
            )
            print(result.run_instructions or result.developer_result or f"Status: {result.overall_status}")

        elif choice == 2:
            project = select_project()
            if project:
                result = resume_project(workflow=workflow, project_id=project.project_id)
                print(result.run_instructions or result.developer_result or f"Status: {result.overall_status}")
        
        elif choice == 3:
            project_path = input("Enter project path : ").strip().strip('"').strip("'")
            if not project_path:
                print("Project path cannot be empty.")
                return

            user_request = input("Enter your request : ").strip()
            if not user_request:
                print("Project request cannot be empty.")
                return

            try:
                project, context = create_existing_project(project_path)
            except (ValueError, OSError) as e:
                print(f"Error opening project: {e}")
                return

            result = execute_existing_project(workflow, project, context, user_request)

            print(result.run_instructions or result.developer_result or f"Status : {result.overall_status}")


if __name__=="__main__":
    main()