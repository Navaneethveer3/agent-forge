from pydantic import BaseModel, Field
from typing import Literal

class Bug(BaseModel):
    id : str = Field(description="id if the bug starts with BUG-.")
    summary : str = Field(description="Short summary of the bug.")
    severity : Literal["low", "high", "critical"]
    path : str = Field(description="The file path where the issue is located.")


class QAReport(BaseModel):
    test_summary : str = Field(description="Overall summary of the testing process and Findings.")
    test_cases : list[str] = Field(description="Test cases executed by the QA agent.")
    total_tests : int
    passed_tests : int
    failed_tests : int

    defects : list[Bug] = Field(description="Detailed description of identified defects, including expected and actual behaviour.")
    recommendations : list[str] = Field(description="Suggested corrections for the identified defects.")
    
    overall_status : Literal["success", "failed", "needs_improvement"]
