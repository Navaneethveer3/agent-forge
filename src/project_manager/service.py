from uuid import uuid4
from pathlib import Path

from schemas.project_registry import ProjectRecord
from project_manager.registry import *
from codebase.project_context import build_project_context



def create_project(project_path : str, project_name : str = "Untitled Project"):
    project_id = str(uuid4())
    thread_id = str(uuid4())

    resolved_path = str(Path(project_path).resolve())

    project = ProjectRecord(
        project_id=project_id,
        project_name=project_name,
        project_path=resolved_path,
        thread_id=thread_id,
        status="running",
    )

    register_project(project)

    return project



def update_project(project_id : str, status : str):
    update_project_status(project_id, status)



def create_existing_project(project_path : str):
    root = Path(project_path).resolve()

    if not root.exists() or not root.is_dir():
        raise ValueError(f"Invalid project directory : {root}")
    
    context = build_project_context(str(root))

    project = ProjectRecord(
        project_id=str(uuid4()),
        project_name=root.name,
        project_path=str(root),
        thread_id=str(uuid4()),
        status="running"
    )

    register_project(project)

    return project, context