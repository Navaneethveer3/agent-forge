from pathlib import Path
import re

from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from deepagents.middleware.filesystem import FilesystemMiddleware
from deepagents.backends import LocalShellBackend
from langgraph.types import Command
from langchain.messages import HumanMessage

from langgraph.checkpoint.memory import InMemorySaver

from agents.base_model import get_model
from prompts.developer_prompt import get_developer_prompt
from states.dev_state import DeveloperState
from agents.planner import call_planner_agent
from agents.architect import design_architecture
from tools.dev_tools import create_developer_file_tools


model = get_model()

prompt = get_developer_prompt()


def get_developer_agent(project_path : str, allow_deployment : bool = False):
    project_path = str(Path(project_path).resolve())

    Path(project_path).mkdir(
        parents=True,
        exist_ok=True,
    )

    file_tools = create_developer_file_tools(
        project_path,
        allow_deployment=allow_deployment,
    )

    backend = LocalShellBackend(
        root_dir=project_path,
        virtual_mode=True,
        inherit_env=True,
    )

    middleware = [
        FilesystemMiddleware(
            backend=backend,
            tools=["ls", "read_file", "execute"],
        ),
        HumanInTheLoopMiddleware(
            interrupt_on={
                "execute" : {
                    "allowed_decisions" : [
                        "approve",
                        "reject",
                    ]
                }
            },
            interrupt_mode="per_call"
        )
    ]

    agent = create_agent(
        model=model,
        system_prompt=prompt,
        tools=file_tools,
        state_schema=DeveloperState,
        middleware=middleware,
        checkpointer=InMemorySaver(),
    )

    return agent


if __name__ == "__main__":
    user_request = """
    Build a task management application using:

    - FastAPI
    - React

    For DB use the local session with no external DB.

    The application should support task creation,
    assignment, updating and deletion.
    """

    DEPLOYMENT_KEYWORDS = ("deploy", "docker", "container", "kubernetes", "k8s", "helm", "terraform")
    BLOCKED_DEPLOY_TERMS = ("docker", "docker-compose", "kubectl", "helm", "terraform")
    BLOCKED_TEST_PATTERN = re.compile(
        r"\b(pytest|unittest|jest|vitest|mocha|playwright|cypress)\b|\b(npm|yarn|pnpm)\s+(run\s+)?test\b",
        re.IGNORECASE,
    )
    allow_deployment = any(k in user_request.lower() for k in DEPLOYMENT_KEYWORDS)

    planner_state = call_planner_agent(query=user_request)
    plan = planner_state.plan
    developer_plan = plan.model_copy(
        update={"tasks": [t for t in plan.tasks if t.agent == "developer"]}
    )

    architecture = design_architecture(
        plan=plan,
        user_request=user_request,
    )

    project_path = str(Path("workspace").resolve())
    developer = get_developer_agent(project_path, allow_deployment=allow_deployment)

    config = {
        "configurable" : {
            "thread_id" : "task-management",
        }
    }

    initial_state = {
        "messages" : [HumanMessage(f"""
USER REQUIREMENTS:
{user_request}

DEVELOPER TASKS (from Planner):
{developer_plan.model_dump_json(indent=2)}

ARCHITECTURE:
{architecture.model_dump_json(indent=2)}

WORKSPACE PATH: {project_path}
HOST OS: Windows (cmd.exe)
DEPLOYMENT REQUESTED: {allow_deployment}

Implement ONLY the developer tasks in the assigned workspace. Do NOT write or run any tests (QA handles testing).
""")],
        "user_request" : user_request,
        "project_path" : project_path,
        "planner_plan" : plan.model_dump(),
        "architecture" : architecture.model_dump(),
    }

    result = developer.invoke(
        initial_state,
        config=config,
        version="v2",
    )

    while result.interrupts:
        decisions = {}
        for item in result.interrupts:
            print("\nCOMMAND APPROVAL REQUIRED")
            print(item.value)
            cmd = item.value.get("args", {}).get("command", "").lower()
            if not allow_deployment and any(term in cmd for term in BLOCKED_DEPLOY_TERMS):
                print("REJECTED: Deployment/Docker command blocked.")
                decisions[item.id] = {
                    "type": "reject",
                    "message": "Deployment/Docker commands are not allowed unless explicitly requested by the user.",
                }
            elif BLOCKED_TEST_PATTERN.search(cmd):
                print("REJECTED: Test command blocked (QA handles testing).")
                decisions[item.id] = {
                    "type": "reject",
                    "message": "Running tests or test frameworks is not allowed for the Developer agent. Testing is handled by the QA Agent.",
                }
            else:
                decisions[item.id] = {"type": "approve"}

        result = developer.invoke(
            Command(resume=decisions),
            config=config,
            version="v2",
        )

    for msg in result.value["messages"]:
        print(f"[{type(msg).__name__}]", getattr(msg, "tool_calls", None) or msg.content)

    print("\nDEVELOPER RESPONSE :")
    print(result.value["messages"][-1].content)