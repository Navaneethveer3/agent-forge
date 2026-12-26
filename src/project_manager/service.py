import uuid
from pathlib import Path

from schemas.project_registry import ProjectRecord
from project_manager.registry import *



def create_project(project_path : str, project_name : str = "Untitled Project"):
    project_id = str(uuid.uuid4())
    thread_id = str(uuid.uuid4())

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
