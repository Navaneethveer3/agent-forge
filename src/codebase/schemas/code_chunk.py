from pydantic import BaseModel, Field
from typing import Literal

class CodeChunk(BaseModel):
    chunk_id : str
    project_id : str
    file_path : str
    language : str
    symbol_name : str
    symbol_type : Literal["function", "method", "class", "imports"]
    parent_symbol : str | None = None
    start_line : int
    end_line : int
    content : str