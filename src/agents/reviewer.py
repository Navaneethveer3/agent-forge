from deepagents.middleware.filesystem import FilesystemMiddleware
from deepagents.backends import LocalShellBackend
from pathlib import Path
from langchain.messages import HumanMessage
from langchain.agents import create_agent

from states.planner_state import PlannerPlan
from states.architect_state import ArchitectState
from states.reviewer_state import ReviewerReport

from prompts.reviewer_prompt import get_reviewer_prompt
from agents.base_model import get_model



model = get_model()

prompt = get_reviewer_prompt()


def get_reviewer_agent(project_path : str):

    project_path = str(Path(project_path).resolve())

    Path(project_path).mkdir(
        parents=True,
        exist_ok=True,
    )

    backend = LocalShellBackend(
        root_dir=project_path,
        virtual_mode=True,
        inherit_env=True,
    )

    middleware = [
        FilesystemMiddleware(
            backend=backend,
            tools=["ls", "grep", "glob", "read_file"],
        )
    ]

    return create_agent(
        model=model,
        system_prompt=prompt,
        middleware=middleware,
        response_format=ReviewerReport,
    )


def call_reviewer_agent(user_request : str, plan : PlannerPlan, architecture : ArchitectState,
                        project_path : str):
    
    agent = get_reviewer_agent(project_path)

    message = f"""
    ORIGINAL USER REQUIREMENTS:
    {user_request}

    PROJECT PLAN:
    {plan.model_dump_json(indent=2)}

    TECHNICAL ARCHITECTURE:
    {architecture.model_dump_json(indent=2)}

    PROJECT WORKSPACE:
    {project_path}

    Your task is to inspect the actual implementation and
    evaluate its code quality, security, maintainability,
    and architectural consistency.

    Do not modify any application files.

    Return a structured ReviewerReport.
    """

    response = agent.invoke({
        "messages" : [HumanMessage(message)]
    })

    print("\n\n---REVIEWER AGENT CALLED---")

    return response["structured_response"]



# user_request =  """
# Build a simple calculator application.

# Requirements:
# 1. Addition should return the sum of two numbers.
# 2. Division should return the quotient.
# 3. Division by zero should be handled gracefully.
# """

# project_path = str(Path("workspace").resolve())

# planner_plan = PlannerPlan(
#     name="Calculator Application",

#     description="A simple calculator application supporting addition and division.",

#     requirements=[
#         "Addition should return the sum of two numbers.",
#         "Division should return the quotient.",
#         "Division by zero should be handled gracefully."
#     ],

#     features=[
#         "Addition",
#         "Division",
#         "Division by zero handling"
#     ],

#     implementation="Implement a modular Python calculator with separate functions for each operation.",

#     tasks=[
#         {
#             "task_id": "T-1",
#             "description": "Implement the addition function.",
#             "agent": "developer",
#             "dependencies": [],
#             "deliverables": ["src/calculator.py"]
#         },
#         {
#             "task_id": "T-2",
#             "description": "Implement division with division-by-zero handling.",
#             "agent": "developer",
#             "dependencies": ["T-1"],
#             "deliverables": ["src/calculator.py"]
#         },
#         {
#             "task_id": "T-3",
#             "description": "Test calculator functionality.",
#             "agent": "qa",
#             "dependencies": ["T-1", "T-2"],
#             "deliverables": ["tests/test_calculator.py"]
#         }
#     ]
# )

# architecture = ArchitectState(
#     architecture_style="Simple modular architecture",
#     technology_stack=["Python"],
#     components=[
#         "Calculator module",
#         "Test module"
#     ],
#     database_design=[],
#     api_design=[],
#     implementation_guidelines=[
#         "Keep calculation functions independent.",
#         "Handle division by zero gracefully."
#     ]
# )

# review_report = call_reviewer_agent(
#     user_request=user_request,
#     plan=planner_plan,
#     architecture=architecture,
#     project_path=project_path,
# )

# print(review_report.model_dump_json(indent=2))