from pydantic import BaseModel, Field
from typing import Literal


class ReviewFinding(BaseModel):
    category : Literal[
        "code_quality", "architecture", "security",
        "maintainability", "performance", "best_practices",
        "error_handling",
    ]

    severity : Literal["critical", "low", "medium", "high"]
    file_path : str

    description : str = Field(description="Explain the identified issue.")
    recommendation : str = Field(description="Suggest how the issue should be addressed.")


class ReviewerReport(BaseModel):
    review_summary : str
    files_reviewed : list[str]
    findings : list[ReviewFinding] = Field(default_factory=list)
    positive_observations : list[str] = Field(default_factory=list)
    recommendations : list[str] = Field(default_factory=list)

    overall_status : Literal["approved", "approved_with_suggestions", "changes_requested"]