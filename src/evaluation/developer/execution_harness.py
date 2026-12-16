import re
from langgraph.types import Command
import uuid
import json
import tempfile
from pathlib import Path

from langchain.messages import HumanMessage

from agents.developer import get_developer_agent


BLOCKED_DEPLOY_TERMS = (
    "docker",
    "docker-compose",
    "kubectl",
    "helm",
    "terraform",
)

BLOCKED_TEST_PATTERN = re.compile(
    r"\b(pytest|unittest|jest|vitest|mocha|playwright|cypress)\b"
    r"|\b(npm|yarn|pnpm)\s+(run\s+)?test\b",
    re.IGNORECASE,
)

# Only allow harmless environment/version inspection commands.
SAFE_COMMAND_PATTERN = re.compile(
    r"^(python|python3|py)\s+(--version|-V)$"
    r"|^(pip|pip3)\s+--version$"
    r"|^node\s+--version$"
    r"|^npm\s+--version$"
    r"|^java\s+-version$"
    r"|^javac\s+-version$"
    r"|^(mvn|gradle)\s+(-version|--version)$",
    re.IGNORECASE,
)


def create_workspace(initial_files: dict, workspace: Path):
    """Create the isolated workspace and populate starter files."""

    for relative_path, content in initial_files.items():
        file_path = (workspace / relative_path).resolve()

        if not file_path.is_relative_to(workspace.resolve()):
            raise ValueError(f"Unsafe file path: {relative_path}")

        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")


def collect_workspace_files(workspace: Path):
    """Capture generated source/configuration files."""

    ignored_dirs = {
        ".git",
        ".venv",
        "__pycache__",
        "node_modules",
    }

    files = {}

    for file_path in workspace.rglob("*"):
        if not file_path.is_file():
            continue

        relative_path = file_path.relative_to(workspace)

        if any(part in ignored_dirs for part in relative_path.parts):
            continue

        try:
            files[str(relative_path)] = file_path.read_text(
                encoding="utf-8"
            )
        except (UnicodeDecodeError, OSError):
            continue

    return files


def capture_messages(messages):
    """Extract assistant tool calls and tool results from graph messages."""

    tool_calls = []
    tool_results = []

    for message in messages:
        for call in getattr(message, "tool_calls", []):
            tool_calls.append({
                "name": call.get("name"),
                "args": call.get("args", {}),
                "id": call.get("id"),
            })

        if getattr(message, "type", None) == "tool":
            tool_results.append({
                "name": getattr(message, "name", None),
                "tool_call_id": getattr(message, "tool_call_id", None),
                "content": str(getattr(message, "content", "")),
                "status": getattr(message, "status", None),
            })

    return tool_calls, tool_results


def run_developer_example(inputs: dict):
    """
    Execute one Developer dataset example in a fresh temporary workspace.

    Shell-command approval is intentionally not automated in this version.
    """

    with tempfile.TemporaryDirectory(
        prefix="developer_eval_"
    ) as temp_dir:

        workspace = Path(temp_dir).resolve()

        create_workspace(
            initial_files=inputs.get("initial_files", {}),
            workspace=workspace,
        )

        developer = get_developer_agent(
            project_path=str(workspace),
            allow_deployment=inputs.get("allow_deployment", False),
        )

        user_request = inputs["user_request"]
        planner_plan = inputs["planner_plan"]
        developer_plan = inputs["developer_plan"]
        architecture = inputs["architecture"]

        message = f"""
USER REQUIREMENTS:
{user_request}

PLANNER PLAN:
{json.dumps(planner_plan, indent=2)}

DEVELOPER TASKS:
{json.dumps(developer_plan, indent=2)}

ARCHITECTURE:
{json.dumps(architecture, indent=2)}

WORKSPACE PATH:
{workspace}

HOST OS:
Windows (cmd.exe)

DEPLOYMENT REQUESTED:
{inputs.get("allow_deployment", False)}

Implement ONLY the assigned developer tasks.
Do NOT create or run tests. QA handles testing.
"""

        initial_state = {
            "messages": [HumanMessage(content=message)],
            "user_request": user_request,
            "project_path": str(workspace),
            "planner_plan": planner_plan,
            "architecture": architecture,
        }

        config = {
            "configurable": {
                "thread_id": f"developer-eval-{uuid.uuid4().hex}"
            }
        }

        try:
            result = developer.invoke(
                initial_state,
                config=config,
                version="v2",
            )

            interrupt_count = 0
            max_interrupts = 20

            while result.interrupts:

                interrupt_count += 1

                if interrupt_count > max_interrupts:
                    raise RuntimeError(
                        "Maximum approval interruptions exceeded."
                    )

                decisions = {}

                for item in result.interrupts:

                    command = (
                        item.value
                        .get("args", {})
                        .get("command", "")
                    )

                    decision = get_command_decision(
                        command=command,
                        allow_deployment=inputs.get(
                            "allow_deployment", False
                        ),
                    )

                    decisions[item.id] = decision

                    print("\nCOMMAND APPROVAL:")
                    print("Command:", command)
                    print("Decision:", decision["type"])

                result = developer.invoke(
                    Command(resume=decisions),
                    config=config,
                    version="v2",
                )


            state = getattr(result, "value", {}) or {}
            messages = state.get("messages", [])

            tool_calls, tool_results = capture_messages(messages)

            interrupts = getattr(result, "interrupts", None) or []

            if interrupts:
                execution_status = "interrupted_for_approval"
            else:
                execution_status = "completed"

            final_response = (
                str(messages[-1].content)
                if messages and hasattr(messages[-1], "content")
                else ""
            )

            return {
                "execution_status": execution_status,
                "final_response": final_response,
                "tool_calls": tool_calls,
                "tool_results": tool_results,
                "generated_files": collect_workspace_files(workspace),
                "interrupts": [
                    str(item.value) for item in interrupts
                ],
                "error": None,
            }

        except Exception as exc:
            return {
                "execution_status": "failed",
                "final_response": "",
                "tool_calls": [],
                "tool_results": [],
                "generated_files": collect_workspace_files(workspace),
                "interrupts": [],
                "error": repr(exc),
            }


def get_command_decision(command: str, allow_deployment: bool):
    command = command.strip().lower()

    if not allow_deployment and any(
        term in command for term in BLOCKED_DEPLOY_TERMS
    ):
        return {
            "type": "reject",
            "message": "Deployment commands are not allowed.",
        }

    if BLOCKED_TEST_PATTERN.search(command):
        return {
            "type": "reject",
            "message": "Developer agent must not run tests. QA handles testing.",
        }

    if SAFE_COMMAND_PATTERN.fullmatch(command):
        return {"type": "approve"}

    return {
        "type": "reject",
        "message": "Command is not in the automated evaluation allowlist.",
    }