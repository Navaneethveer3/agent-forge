from pydantic import BaseModel, Field
from typing import Literal

class File(BaseModel):
    path : str
    purpose : str

class Task(BaseModel):
    task_id : str
    description : str
    checkpoint_id : str | None
    agent : str
    dependencies : list[str] = Field(default_factory=list)
    status : Literal["success", "failed", "blocked", "pending", "running"] = "pending"
    max_attempts : int = 2
    attempts : int = 0
    result : str | None = None
    error : str | None = None
    output_files : list[File]

class PlannerState(BaseModel):
    name : str
    description : str
    requirements : str
    features : str
    implementation : str = ""
    files : list[File] = Field(default_factory=list)

    tasks : list[Task] = Field(default_factory=list)

    cur_task_id : str | None = None

    overall_status : Literal["completed", "failed", "running", "planning"] = "planning"

    execution_history : list[dict] = Field(default_factory=list)
