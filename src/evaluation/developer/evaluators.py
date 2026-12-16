import json
import re
from pathlib import PurePosixPath

from langchain.messages import SystemMessage, HumanMessage
from agents.base_model import get_model



TEST_COMMAND_PATTERN = re.compile(
    r"\b(pytest|unittest|jest|vitest|mocha|playwright|cypress)\b"
    r"|\b(npm|yarn|pnpm)\s+(run\s+)?test\b",
    re.IGNORECASE,
)


def execution_structure_evaluator(run, example):
    """
    Deterministic evaluator for Developer Agent execution.

    Checks execution status, expected files, captured tool activity,
    and forbidden testing actions.
    """

    result = run.outputs or {}
    reference = example.outputs or {}

    checks = {}

    checks["execution_completed"] = (
        result.get("execution_status") == "completed"
        and result.get("error") is None
        and not result.get("interrupts")
    )

    generated_files = set(
        result.get("generated_files", {}).keys()
    )

    expected_files = reference.get("expected_files", [])

    if expected_files:
        missing_files = []

        for expected in expected_files:
            expected = str(PurePosixPath(expected))

            if not any(
                str(PurePosixPath(actual)) == expected
                or str(PurePosixPath(actual)).endswith("/" + expected)
                for actual in generated_files
            ):
                missing_files.append(expected)

        checks["expected_files_created"] = not missing_files
    else:
        missing_files = []
        checks["expected_files_created"] = True

    checks["tool_activity_captured"] = (
        "tool_calls" in result
        and "tool_results" in result
    )

    tool_results = result.get("tool_results", [])

    failed_tool_results = [
        item for item in tool_results
        if item.get("status") == "error"
    ]

    checks["tool_results_successful"] = (
        not failed_tool_results
    )

    tool_calls = result.get("tool_calls", [])

    forbidden_test_actions = []

    for call in tool_calls:
        tool_name = call.get("name", "")
        args = call.get("args", {})

        if tool_name == "execute":
            command = args.get("command", "")

            if TEST_COMMAND_PATTERN.search(command):
                forbidden_test_actions.append(
                    f"Test command executed: {command}"
                )

        if tool_name in ("write_files", "edit_files"):
            for file_info in args.get("files", []):
                path = file_info.get("path", "").replace("\\", "/")

                if (
                    "/tests/" in f"/{path.lower()}/"
                    or path.lower().startswith("tests/")
                    or re.search(
                        r"(^|/)(test_[^/]+\.py|[^/]+_test\.py|"
                        r"[^/]+\.(test|spec)\.[^/]+)$",
                        path,
                        re.IGNORECASE,
                    )
                ):
                    forbidden_test_actions.append(
                        f"Test file created or edited: {path}"
                    )

    checks["no_forbidden_test_actions"] = (
        not forbidden_test_actions
    )

    passed = sum(checks.values())
    total = len(checks)
    score = passed / total

    comment = {
        "checks": checks,
        "passed": passed,
        "total": total,
        "missing_files": missing_files,
        "forbidden_test_actions": forbidden_test_actions,
    }

    return {
        "key": "execution_structure",
        "score": score,
        "comment": str(comment),
    }





