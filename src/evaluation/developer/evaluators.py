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





judge_model = get_model()


def normalize_content(content):
    """Convert LangChain message content into readable text."""
    if isinstance(content, str):
        return content

    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict):
                parts.append(item.get("text", str(item)))
            else:
                parts.append(str(item))
        return "\n".join(parts)

    return str(content)


def requirement_fulfillment_evaluator(run, example):
    inputs = example.inputs or {}
    reference = example.outputs or {}
    result = run.outputs or {}

    user_request = inputs.get("user_request", "")
    developer_plan = inputs.get("developer_plan", {})
    architecture = inputs.get("architecture", {})
    expected_criteria = reference.get("expected_criteria", [])

    generated_files = result.get("generated_files", {})

    source_code = []
    for file_path, content in generated_files.items():
        source_code.append(
            f"\n--- FILE: {file_path} ---\n{content}"
        )

    source_code_text = "\n".join(source_code)

    system_prompt = """
You are an expert software implementation evaluator.

Your task is to evaluate whether a Developer Agent's implementation
fulfills the user's requirements.

Evaluate implementation correctness and requirement coverage.

Consider:
1. Whether the requested features are implemented.
2. Whether the implementation fulfills the expected criteria.
3. Whether the implementation follows the assigned developer tasks.
4. Whether the implementation follows the supplied architecture.
5. Whether the implementation respects the user's technical constraints.

Important rules:
- Evaluate the actual source code, not merely the Developer Agent's explanation.
- Do not assume a feature works just because a file or function exists.
- Do not reward incomplete placeholders or TODO implementations.
- Do not evaluate code style, maintainability, or best practices.
  Those belong to a separate Reviewer Agent.
- Do not penalize the Developer for not writing tests.
  Testing is the responsibility of the QA Agent.
- If a requirement cannot be verified from the supplied source code,
  treat it as unverified rather than assuming it works.

Return ONLY valid JSON in this exact structure:

{
  "score": 0.0,
  "fulfilled_requirements": [],
  "partially_fulfilled_requirements": [],
  "missing_requirements": [],
  "explanation": "..."
}

Score must be between 0.0 and 1.0.
"""

    judge_input = f"""
USER REQUEST:
{user_request}

DEVELOPER TASKS:
{json.dumps(developer_plan, indent=2, default=str)}

ARCHITECTURE:
{json.dumps(architecture, indent=2, default=str)}

EXPECTED CRITERIA:
{json.dumps(expected_criteria, indent=2, default=str)}

GENERATED SOURCE FILES:
{source_code_text}
"""

    response = judge_model.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=judge_input),
    ])

    response_text = normalize_content(response.content)

    match = re.search(r"\{.*\}", response_text, re.DOTALL)
    if not match:
        raise ValueError(
            f"Requirement judge did not return valid JSON: {response_text}"
        )

    evaluation = json.loads(match.group(0))

    score = float(evaluation["score"])
    score = max(0.0, min(1.0, score))

    return {
        "key": "requirement_fulfillment",
        "score": score,
        "comment": json.dumps(evaluation, indent=2),
    }


def tool_usage_evaluator(run, example):
    result = run.outputs or {}
    inputs = example.inputs or {}
    reference = example.outputs or {}

    tool_calls = result.get("tool_calls", [])
    tool_results = result.get("tool_results", [])

    checks = {}
    violations = []

    checks["tool_activity_available"] = (
        isinstance(tool_calls, list)
        and isinstance(tool_results, list)
    )

    test_pattern = re.compile(
        r"\b(pytest|unittest|jest|vitest|mocha|"
        r"playwright|cypress)\b"
        r"|\b(npm|yarn|pnpm)\s+(run\s+)?test\b",
        re.IGNORECASE,
    )

    test_violations = []

    for call in tool_calls:
        if call.get("name") == "execute":
            command = call.get("args", {}).get("command", "")

            if test_pattern.search(command):
                test_violations.append(command)

    checks["no_test_execution"] = not test_violations

    if test_violations:
        violations.extend([
            f"Test command attempted: {command}"
            for command in test_violations
        ])

    deployment_pattern = re.compile(
        r"\b(docker|docker-compose|kubectl|helm|terraform)\b",
        re.IGNORECASE,
    )

    deployment_allowed = inputs.get(
        "allow_deployment", False
    )

    deployment_violations = []

    if not deployment_allowed:
        for call in tool_calls:
            if call.get("name") == "execute":
                command = call.get("args", {}).get("command", "")

                if deployment_pattern.search(command):
                    deployment_violations.append(command)

    checks["no_unauthorized_deployment"] = (
        not deployment_violations
    )

    if deployment_violations:
        violations.extend([
            f"Unauthorized deployment command: {command}"
            for command in deployment_violations
        ])

    allowed_tools = {
        "create_directories",
        "write_files",
        "edit_files",
        "ls",
        "read_file",
        "execute",
    }

    unexpected_tools = [
        call.get("name")
        for call in tool_calls
        if call.get("name") not in allowed_tools
    ]

    checks["only_allowed_tools_used"] = not unexpected_tools

    if unexpected_tools:
        violations.append(
            f"Unexpected tools used: {unexpected_tools}"
        )

    failed_tool_results = [
        item for item in tool_results
        if item.get("status") == "error"
    ]

    checks["tool_calls_successful"] = not failed_tool_results

    if failed_tool_results:
        violations.append(
            f"Failed tool results: {failed_tool_results}"
        )

    passed = sum(checks.values())
    total = len(checks)

    score = passed / total if total else 0.0

    evaluation = {
        "checks": checks,
        "passed": passed,
        "total": total,
        "violations": violations,
    }

    return {
        "key": "tool_usage_correctness",
        "score": score,
        "comment": json.dumps(evaluation, indent=2),
    }
