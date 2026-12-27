from pathlib import Path
from langchain.messages import HumanMessage
from langgraph.graph import StateGraph, START, END
from langgraph.types import Command

from agents.base_model import get_model
from states.planner_state import PlannerState

from graph.nodes import *
from project_manager.service import create_project, update_project
from project_manager.status import sync_project_status
from agents.developer import BLOCKED_DEPLOY_TERMS, BLOCKED_TEST_PATTERN, cli_approval_handler
from agents.qa import BLOCKED_QA_SHELL_PATTERN



def complete_node(state : PlannerState):
    project_root = Path(state.project_path).resolve() if state.project_path else None
    ignored_dirs = {".git", ".venv", "venv", "__pycache__", "node_modules", "dist", "build", ".next", "large_tool_results"}
    key_filenames = {"package.json", "requirements.txt", "pyproject.toml", "main.py", "app.py", "server.py", "index.html", ".env.example"}

    file_list = []
    key_snippets = []

    if project_root and project_root.is_dir():
        for path in sorted(project_root.rglob("*")):
            rel = path.relative_to(project_root)
            if any(part.lower() in ignored_dirs for part in rel.parts):
                continue
            if path.is_file():
                file_list.append(str(rel))
                if path.name.lower() in key_filenames and len(key_snippets) < 8:
                    try:
                        content = path.read_text(encoding="utf-8", errors="replace")[:1500]
                        key_snippets.append(f"--- {rel} ---\n{content}")
                    except OSError:
                        pass

    fallback_guide = (
        f"Project location: {project_root or state.project_path}\n"
        f"Files: {', '.join(file_list[:20]) or 'None found'}"
    )

    try:
        model = get_model()
        prompt = f"""
You are writing the final user-facing "How to Run" guide for a completed software project.

PROJECT NAME: {state.plan.name if state.plan else "Application"}
WORKSPACE PATH: {project_root or state.project_path}
HOST OS: Windows

ARCHITECTURE:
{state.architecture.model_dump_json(indent=2) if state.architecture else "N/A"}

ACTUAL PROJECT FILES:
{chr(10).join(file_list[:60]) or "None"}

KEY FILE CONTENTS:
{chr(10).join(key_snippets) or "None"}

Write clear, step-by-step instructions telling the user how to run the application right now on Windows:
1. Project directory (`cd ...`).
2. Prerequisites or dependency installation commands (only if needed, matching the actual `requirements.txt` / `package.json`).
3. Exact commands to start the backend and/or frontend (matching the actual entry-point files above).
4. URL / port or UI launch instruction to access the running app.

Only reference files, scripts, and commands that actually exist in the files above. Be concise and practical.
"""
        response = model.invoke([HumanMessage(content=prompt)])
        run_instructions = response.text.strip() or fallback_guide
    except Exception:
        run_instructions = fallback_guide

    return {
        "overall_status" : "completed",
        "run_instructions" : run_instructions,
    }

def human_review_node(state : PlannerState):
    return {
        "overall_status" : "failed"
    }

def build_workflow(checkpointer=None):

    builder = StateGraph(PlannerState)

    builder.add_node("planner", planner_node)
    builder.add_node("architect", architect_node)
    builder.add_node("dispatcher", task_dispatcher_node)
    builder.add_node("developer_task", developer_task_node)
    builder.add_node("prepare_task_retry", prepare_task_retry_node)
    builder.add_node("qa", qa_node)
    builder.add_node("reviewer", reviewer_node)
    builder.add_node("prepare_correction", correction_node)
    builder.add_node("developer_correction", developer_node)
    builder.add_node("complete", complete_node)
    builder.add_node("failure", workflow_failure_node)
    builder.add_node("human_review", human_review_node)


    builder.add_edge(START, "planner")
    builder.add_edge("planner", "architect")
    builder.add_edge("architect", "dispatcher")

    builder.add_conditional_edges(
        "dispatcher",
        route_task_dispatcher,
        {
            "execute_task" : "developer_task",
            "qa" : "qa",
            "failure" : "failure",
        }
    )

    builder.add_conditional_edges(
        "developer_task",
        route_after_task,
        {
            "dispatch" : "dispatcher",
            "retry" : "prepare_task_retry",
        }
    )

    builder.add_edge("prepare_task_retry", "developer_task")


    builder.add_edge("qa", "reviewer")

    builder.add_conditional_edges(
        "reviewer",
        route_after_review,
        {
            "complete" : "complete",
            "correction" : "prepare_correction",
            "human_review" : "human_review",
        }
    )

    builder.add_edge("prepare_correction", "developer_correction")
    builder.add_edge("developer_correction", "qa")

    builder.add_edge("complete", END)
    builder.add_edge("failure", END)
    builder.add_edge("human_review", END)

    return builder.compile(checkpointer=checkpointer)


def start_new_project(user_request : str, project_path : str):
    project = create_project(project_path)

    config = {
        "configurable" : {
            "thread_id" : project.thread_id
        }
    }

    initial_state = {
        "user_request" : user_request,
        "project_id" : project.project_id,
        "project_mode" : "new",
        "project_path" : project.project_path,
    }

    return initial_state, config


def resolve_interrupt_decisions(interrupts, active_nodes, allow_deployment: bool = False) -> dict:
    """Resolve pending HITL interrupts with deploy/test/QA-shell guards."""
    decisions = {}
    for item in interrupts:
        tool_name = item.value.get("name", "")
        cmd = item.value.get("args", {}).get("command", "")

        if any(n in active_nodes for n in ("developer_task", "developer_correction")) and tool_name == "execute":
            cmd_lower = cmd.lower()
            if not allow_deployment and any(term in cmd_lower for term in BLOCKED_DEPLOY_TERMS):
                decisions[item.id] = {
                    "type": "reject",
                    "message": "Deployment commands are not allowed",
                }
                continue
            if BLOCKED_TEST_PATTERN.search(cmd_lower):
                decisions[item.id] = {
                    "type": "reject",
                    "message": "Testing is handled by the QA Agent.",
                }
                continue

        if "qa" in active_nodes and tool_name == "execute" and BLOCKED_QA_SHELL_PATTERN.search(cmd):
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
            continue

        decisions[item.id] = cli_approval_handler(item)
    return decisions


def run_with_interrupts(workflow, initial_input, config, allow_deployment: bool = False):
    """Run or resume a workflow until completion, resolving HITL interrupts."""
    result = workflow.invoke(initial_input, config=config, version="v2")
    while result.interrupts:
        active_nodes = workflow.get_state(config).next
        decisions = resolve_interrupt_decisions(
            result.interrupts, active_nodes, allow_deployment=allow_deployment
        )
        result = workflow.invoke(Command(resume=decisions), config=config, version="v2")
    return result.value


def _execute_project(workflow, project, initial_state: dict, user_request: str):
    """Execute a registered project workflow and keep its DB status in sync."""
    config = {
        "configurable": {
            "thread_id": project.thread_id
        }
    }

    try:
        allow_deployment = any(
            keyword in user_request.lower()
            for keyword in ("deploy", "docker", "container", "kubernetes", "k8s", "helm", "terraform")
        )

        final_state = run_with_interrupts(
            workflow, initial_state, config=config, allow_deployment=allow_deployment
        )

        sync_project_status(workflow, project.project_id, project.thread_id)

        return final_state

    except Exception:
        try:
            sync_project_status(workflow, project.project_id, project.thread_id)
        except Exception:
            update_project(project.project_id, "failed")
        raise


def execute_new_project(workflow, project, user_request : str):
    initial_state = {
        "user_request" : user_request,
        "project_id" : project.project_id,
        "project_mode" : "new",
        "project_path" : project.project_path
    }
    return _execute_project(workflow, project, initial_state, user_request)


def execute_existing_project(workflow, project, project_context, user_request):
    initial_state = {
        "user_request" : user_request,
        "project_id" : project.project_id,
        "project_mode" : "existing",
        "project_path" : project.project_path,
        "project_context" : project_context
    }
    return _execute_project(workflow, project, initial_state, user_request)





