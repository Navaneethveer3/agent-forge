from pydantic import BaseModel, Field

class ArchitectState(BaseModel):
    architecture_style : str
    technology_stack : list[str]
    components : list[str]
    database_design : list[str]
    api_design : list[str] = Field(default_factory=list)
    implementation_guidelines : list[str]