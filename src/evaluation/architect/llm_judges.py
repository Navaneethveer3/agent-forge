from pydantic import BaseModel, Field
from agents.base_model import get_model


class ArchitectureJudgement(BaseModel):
    score : float = Field(ge=0.0, le=1.0, description="Overall architecture score")
    reasoning : str = Field(description="Explanation supporting the relevance score")


model = get_model()

judge_model = model.with_structured_output(ArchitectureJudgement)

RELEVANCE_PROMPT = """
You are an experienced software architect evaluating the relevance
of an AI-generated software architecture.

Your task is to determine whether the generated architecture
properly addresses the original user request and the Planner's plan.

Evaluate these dimensions:

1. Requirement Coverage (40%):
   - Does the architecture support the requested functionality?
   - Are the important features represented through components,
     database design, APIs, or implementation guidelines?
   - Are important requirements overlooked?

2. Planner Alignment (25%):
   - Does the architecture follow the Planner's implementation strategy?
   - Does it preserve the major responsibilities and features
     identified by the Planner?
   - Does it introduce unjustified changes to the planned scope?

3. Technology Compliance (25%):
   - Does the architecture preserve explicitly requested technologies?
   - Does it avoid replacing requested technologies?
   - Are additional technologies reasonable and compatible?

4. Scope Alignment (10%):
   - Does the architecture remain within the requested project scope?
   - Does it avoid unrelated functionality?
   - Does it avoid unnecessary architectural complexity?

Scoring:
1.0  = Fully relevant and aligned with the requirements.
0.75 = Mostly relevant with minor omissions.
0.5  = Partially relevant with significant omissions.
0.25 = Mostly irrelevant or poorly aligned.
0.0  = Completely unrelated to the requested project.

Important rules:

- The original user request is the primary source of requirements.
- The PlannerPlan provides additional implementation context.
- Explicit user technology requirements must always be respected.
- Do not penalize reasonable choices for unspecified technologies.
- Do not require a particular architecture style unless specified.
- For ambiguous requirements, reward reasonable assumptions
  and avoid penalizing the Architect for not inventing details.
- Do not evaluate technical feasibility or architecture quality here.
  Those belong to separate evaluators.
- Do not expect deployment infrastructure such as Docker
  unless the user explicitly requests it.

Return an overall score and detailed reasoning.
"""