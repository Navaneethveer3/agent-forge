from langchain_core.messages import AnyMessage
from pydantic import BaseModel, Field
from typing import Literal

from states.architect_state import ArchitectState
from states.qa_state import QAReport
from states.reviewer_state import ReviewerReport

class File(BaseModel):
    path : str
    purpose : str

class Task(BaseModel):
    task_id : str = Field(description="The id should be starting with 'T-'.")
    description : str
    thread_id : str | None = None
    agent : Literal["architect", "developer", "qa", "reviewer"]
    dependencies : list[str] = Field(default_factory=list)
    deliverables : list[str] = Field(default_factory=list)


class TaskRuntime(BaseModel):
    thread_id : str | None = None
    last_checkpoint_id : str | None = None
    status : Literal["success", "failed", "blocked", "pending", "running"] = "pending"
    max_attempts : int = 2
    attempts : int = 0
    result : str | None = None
    error : str | None = None
    output_files : list[File] = Field(default_factory=list)


class PlannerPlan(BaseModel):
    name : str = Field(description="Name of the project")
    description : str = Field(description="Overview of the project")
    requirements : list[str] = Field(description="Functional and non-functional requirements")
    features : list[str] = Field(description="Main features of the project")
    implementation : str = Field(description="High-level implementation strategy")
    tasks : list[Task] = Field(description="Ordered collection of execution tasks "
    "with agent assignments and dependencies")


class PlannerState(BaseModel):
    user_request : str | None = None
    messages : list[AnyMessage] = Field(default_factory=list)
    project_id : str | None = None
    project_mode : Literal["new", "existing"] = "new"
    project_path : str | None = None
    plan : PlannerPlan | None = None
    task_runtime : dict[str, TaskRuntime] = Field(default_factory=dict)
    cur_task_id : str | None = None
    overall_status : Literal["completed", "failed", "running", "planning"] = "planning"
    execution_history : list[dict] = Field(default_factory=list)
    architecture : ArchitectState | None = None
    qa_report : QAReport | None = None
    reviewer_report : ReviewerReport | None = None
    developer_result : str | None = None
    run_instructions : str | None = None
    correction_attempts : int = 0
    correction_request : str | None = None
    task_retry_feedback : str | None = None
    verified_environment : str | None = None
    project_context : dict | None = None