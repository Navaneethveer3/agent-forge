from pydantic import BaseModel
from typing import Literal


class CodeRelationship(BaseModel):
    project_id : str

    source_file : str
    source_symbol : str
    source_symbol_type : str

    target_name : str
    target_expression : str | None = None

    relationship_type : Literal["calls", "imports", "inherits"]

    line_number : int
    resolved_file : str | None = None
    resolved_symbol : str | None = None