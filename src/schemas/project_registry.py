from pydantic import BaseModel
from typing import Literal

class ProjectRecord(BaseModel):
    project_id : str
    project_name : str
    project_path : str
    thread_id : str
    status : Literal["running", "interrupted", "failed", "completed"] = "running"