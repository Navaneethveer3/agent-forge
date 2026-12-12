from agents.architect import model
from anthropic.lib import middleware
from pathlib import Path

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


model = get_model()

prompt = get_developer_prompt()


def get_developer_agent(project_path : str):
    project_path = str(Path(project_path).resolve())

    Path(project_path).mkdir(
        parents=True,
        exist_ok=True,
    )

    backend = LocalShellBackend(
        root_dir=project_path,
        virtual_mode=True,
    )

    middleware = [
        FilesystemMiddleware(
            backend=backend,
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
        state_schema=DeveloperState,
        middleware=middleware,
        checkpointer=InMemorySaver(),
    )

    return agent


plan = call_planner_agent(query="Build a task management application using")

architecture = design_architecture(
    plan=plan,
    user_request=(
        "Build a task management application using"
    )
)

project_path = "workspace"
developer = get_developer_agent(project_path)

config = {
    "configurable" : {
        "thread_id" : "task-management",
    }
}

user_request = """
Build a task management application using:

- Spring Boot
- React
- PostgreSQL
- Kafka

The application should support task creation,
assignment, updating and deletion.
"""

initial_state = {
    "messages" : [HumanMessage(f"""
USER REQUIREMENTS:
{user_request}

PLANNER PLAN:
{plan.model_dump_json(indent=2)}

ARCHITECTURE:
{architecture.model_dump_json(indent=2)}

Implement the project in the assigned workspace.
""")],
"user_request" : user_request,
"project_path" : project_path,
"plan" : plan.model_dump(),
"architecture" : architecture.model_dump(),
}

result = developer.invoke(
    initial_state,
    config=config,
    version="v2",
)

while result.interrupts:
    for item in result.interrupts:
        print("\nCOMMAND APPROVAL REQUIRED")
        print(item.value)

    decisions = {
        item.id: {"type": "approve"}
        for item in result.interrupts
    }

    result = developer.invoke(
        Command(resume=decisions),
        config=config,
        version="v2",
    )

for msg in result.value["messages"]:
    print(f"[{type(msg).__name__}]", getattr(msg, "tool_calls", None) or msg.content)

print("\nDEVELOPER RESPONSE :")
print(result.value["messages"][-1].content)