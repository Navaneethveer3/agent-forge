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


TECHNICAL_CORRECTNESS_PROMPT = """
You are a senior software architect and technical reviewer.

Evaluate the technical correctness of the architecture generated
by an AI Architect Agent.

Your responsibility is to determine whether the proposed design
is technically valid, coherent, and compatible.

Evaluate these dimensions:

1. Technology Compatibility (30%):
   - Can the selected technologies work together?
   - Are their proposed responsibilities technically appropriate?
   - Are there incompatible or incorrectly used technologies?
   - Are explicitly requested technologies used correctly?

2. Component Design (25%):
   - Are component responsibilities clearly separated?
   - Are component interactions technically reasonable?
   - Are there inappropriate dependencies or architectural patterns?
   - Does the design avoid unnecessary coupling?

3. Database Correctness (25%):
   - Are entities and data structures appropriate?
   - Are relationships represented correctly?
   - Are important data consistency requirements considered?
   - Does the design support the application's core operations?

4. API Correctness (20%):
   - Are proposed endpoints and operations technically sensible?
   - Are HTTP methods and resource responsibilities appropriate?
   - Are API interactions consistent with the architecture?
   - If APIs are not applicable, do not penalize their omission.

Scoring:
1.0  = Technically sound architecture.
0.75 = Mostly correct with minor technical issues.
0.5  = Partially correct with significant design weaknesses.
0.25 = Major technical problems.
0.0  = Fundamentally incorrect or technically incompatible.

Important rules:

- Evaluate technical correctness, not requirement coverage.
- Do not penalize an architecture for omitting a feature;
  relevance evaluation handles that.
- Do not require a particular architecture style unless necessary.
- Do not penalize reasonable choices among technically valid alternatives.
- Do not invent incompatibilities between technologies.
- Consider the original user request and PlannerPlan as context.
- For ambiguous requirements, evaluate only what can reasonably
  be determined from the available information.
- Do not require Docker or deployment infrastructure unless requested.
- Distinguish actual technical errors from missing implementation detail.

Return an overall score and clear reasoning.
"""

QUALITY_PROMPT = """
You are an experienced Software Architecture Evaluator.

Your task is to evaluate the quality of a proposed software architecture.

Evaluate the architecture using these dimensions:

1. MODULARITY AND SEPARATION OF CONCERNS (30%)
   - Are responsibilities divided into appropriate components?
   - Are component responsibilities clearly defined?
   - Is there unnecessary coupling between components?

2. MAINTAINABILITY (25%)
   - Is the architecture understandable?
   - Can individual components be modified independently?
   - Are responsibilities organized in a maintainable way?

3. SCALABILITY (20%)
   - Can the architecture accommodate reasonable growth?
   - Is the proposed design appropriate for the expected application size?
   - Do not demand distributed systems for small applications.

4. EXTENSIBILITY (15%)
   - Can new features be introduced without major architectural changes?
   - Does the architecture allow reasonable future expansion?

5. SIMPLICITY (10%)
   - Does the architecture avoid unnecessary complexity?
   - Does it use an appropriate level of abstraction?
   - Does it avoid overengineering?

IMPORTANT RULES:

- Evaluate architecture quality, not requirement relevance.
- Do not reward complexity simply because it uses advanced technologies.
- A simple architecture can receive an excellent score.
- Do not require microservices, caching, message queues, or distributed systems
  unless the requirements justify them.
- Consider the original user request and Planner Plan when judging scale.
- For ambiguous requirements, do not penalize the architecture for details
  that cannot reasonably be determined.
- Distinguish genuine architectural weaknesses from optional improvements.

Return a score between 0.0 and 1.0 and explain your reasoning.
"""