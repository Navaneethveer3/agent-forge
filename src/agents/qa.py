import re
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command
from langchain.agents.middleware import HumanInTheLoopMiddleware
from deepagents.middleware.filesystem import FilesystemMiddleware
from pathlib import Path
from deepagents.backends import LocalShellBackend
from langchain.messages import HumanMessage
from langchain.agents import create_agent

from agents.base_model import get_model
from agents.developer import cli_approval_handler

from states.planner_state import PlannerPlan
from states.architect_state import ArchitectState
from states.qa_state import QAReport

from prompts.qa_prompt import get_qa_prompt

from tools.qa_tools import create_qa_file_tools



model = get_model()
prompt = get_qa_prompt()

BLOCKED_QA_SHELL_PATTERN = re.compile(
    r"(?:^|[;&|]\s*)(?:mkdir|md|rmdir|rd|del|erase|rm|touch|cat|echo)\b"
    r"|\b(?:python|python3|py)\s+-c\b"
    r"|\bnode\s+(?:-e|--eval)\b"
    r"|(?:>>?|\bOut-File\b|\bSet-Content\b|\bAdd-Content\b)",
    re.IGNORECASE,
)


def get_qa_agent(project_path : str):

    project_path = str(Path(project_path).resolve())

    tools = create_qa_file_tools(project_path)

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
            tools=["grep", "glob", "read_file", "execute"],
        ),
        HumanInTheLoopMiddleware(
            interrupt_on={
                "execute" : {
                    "allowed_decisions" : [
                        "approve",
                        "reject",
                    ]
                },
                "grep" : {
                    "allowed_decisions" : [
                        "approve", "reject"
                    ]
                },
                "glob" : {
                    "allowed_decisions" : [
                        "approve", "reject"
                    ]
                },
                "read_file" : {
                    "allowed_decisions" : [
                        "approve", "reject"
                    ]
                }
            },
            interrupt_mode="per_call"
        )
    ]

    return create_agent(
        model=model,
        tools=tools,
        system_prompt=prompt,
        middleware=middleware,
        response_format=QAReport,
        checkpointer=InMemorySaver(),
    )

def call_qa_agent(user_request : str, plan : PlannerPlan, architecture : ArchitectState,
                project_path : str, verified_environment : str | None = None):
    
    agent = get_qa_agent(project_path)

    config = {
        "configurable" : {
            "thread_id" : f"qa-{Path(project_path).name}"
        }
    }

    message = f"""
    ORIGINAL USER REQUIREMENTS:
    {user_request}

    PROJECT PLAN:
    {plan.model_dump_json(indent=2)}

    TECHNICAL ARCHITECTURE:
    {architecture.model_dump_json(indent=2)}

    PROJECT WORKSPACE:
    {project_path}

    HOST OS: Windows (cmd.exe)

    ENVIRONMENT STATUS: {f"ALREADY VERIFIED ({verified_environment}). Do NOT re-run python --version or prerequisite checks." if verified_environment else "NOT VERIFIED"}

    Your task is to:
    1. Call `inspect_project` and `read_files` to inspect the code.
    2. Write test files inside `tests/` using `write_test_files` (do NOT run `mkdir tests` or `python -c`).
    3. Execute the test suite using `execute` (e.g. `pytest`, `python -m unittest discover -s tests`, or `node tests/<file>.mjs`).
    4. Return a structured QA report based on actual test results against the original requirements.
"""

    response = agent.invoke({
        "messages" : [HumanMessage(message)]
    }, config=config, version="v2")


    while response.interrupts:
        decisions = {}
        for item in response.interrupts:
            tool_name = item.value.get("name", "")
            cmd = item.value.get("args", {}).get("command", "")
            if tool_name == "execute" and BLOCKED_QA_SHELL_PATTERN.search(cmd):
                print(f"REJECTED QA SHELL FILE OPERATION: {cmd[:120]}")
                decisions[item.id] = {
                    "type": "reject",
                    "message": (
                        "Do not use mkdir, python -c, node -e, or shell file commands. "
                        "write_test_files creates tests/ automatically. "
                        "Write your test files under tests/ using write_test_files, "
                        "then run them with pytest, python -m unittest discover -s tests, or node tests/<file>.mjs."
                    ),
                }
            else:
                decisions[item.id] = cli_approval_handler(item)

        response = agent.invoke(
            Command(resume=decisions),
            config=config,
            version="v2"
        )

    print("\n\n---QA AGENT CALLED---")

    return response.value["structured_response"]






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


# qa_report = call_qa_agent(user_request, planner_plan, architecture, project_path)

# print(qa_report.model_dump_json(indent=2))