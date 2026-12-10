from langchain_core.messages import AnyMessage
from pydantic import BaseModel, Field
from typing import Literal

class File(BaseModel):
    path : str
    purpose : str

class Task(BaseModel):
    task_id : str = Field(description="The id should be starting with 'T-'.")
    description : str
    thread_id : str | None = Field(description="It will be assigned during the execution.")
    last_checkpoint_id : str | None = Field(description="It will be assigned during the execution.")
    agent : str
    dependencies : list[str] = Field(default_factory=list)
    status : Literal["success", "failed", "blocked", "pending", "running"] = "pending"
    max_attempts : int = 2
    attempts : int = 0
    result : str | None = None
    error : str | None = None
    output_files : list[File]

class PlannerState(BaseModel):
    messages : list[AnyMessage] = Field(default_factory=list)
    project_id : str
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
