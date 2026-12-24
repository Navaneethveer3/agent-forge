from pydantic import BaseModel, Field
from typing import Literal
from datetime import datetime

class ProjectContext(BaseModel):
    project_id : str = Field(description="Unique identifier of the project")
    name : str = Field(description="Name of the project")
    description : str = Field("", description="Short description of the project")
    project_mode : Literal["new", "existing"] = "new"
    project_path : str = Field(description="Absolute path of the project workspace")
    created_at : datetime = Field(default_factory=datetime.now)
    status : Literal["initialized", "planning", "running", "completed", "failed", "paused"] = "initialized"
